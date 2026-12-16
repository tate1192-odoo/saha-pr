import json
import os
import tempfile
from datetime import timedelta
from unittest.mock import patch

from odoo import fields
from odoo.tests import tagged

from .test_mobile_api import API, MobileApiCase

DEVICE_MODEL = "field.operation.push.device"
MESSAGE_MODEL = "field.operation.push.message"
SERVICE_ACCOUNT_PARAM = "field_operation.push.service_account"
SERVICE_ACCOUNT = {
    "type": "service_account",
    "project_id": "odoo-saha",
    "client_email": "firebase-adminsdk@odoo-saha.iam.gserviceaccount.com",
    "token_uri": "https://oauth2.googleapis.com/token",
    # Only checked for presence here: the token exchange is patched below.
    "private_key": "-----BEGIN PRIVATE KEY-----\nfake\n-----END PRIVATE KEY-----\n",
}
FCM_URL = "https://fcm.googleapis.com/v1/projects/odoo-saha/messages:send"


class PushCase(MobileApiCase):
    """Fixtures shared by the push tests; base fixtures come from MobileApiCase."""

    __test__ = False

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env["ir.config_parameter"].sudo().set_param(
            SERVICE_ACCOUNT_PARAM, json.dumps(SERVICE_ACCOUNT)
        )
        cls.Device = cls.env[DEVICE_MODEL]
        cls.Message = cls.env[MESSAGE_MODEL]

    # helpers -------------------------------------------------------------

    def _register(self, token, target, target_type="fid", platform="android"):
        return self._post(
            API + "/device/push",
            {
                "target": target,
                "target_type": target_type,
                "platform": platform,
                "device_name": "Saha Telefonu",
                "app_version": "1.0.0",
            },
            token,
        )

    def _new_job(self, **values):
        """A job on a day no shared fixture uses, so team constraints pass."""
        defaults = {
            "subject": "Push testi",
            "partner_id": self.partner.id,
            "status": "planned",
            "start_date": fields.Datetime.now() + timedelta(days=30),
        }
        defaults.update(values)
        return self.env["field.operation"].create(defaults)


@tagged("post_install", "-at_install")
class TestFieldOperationMobilePushDevice(PushCase):
    def test_register_stores_the_target_for_the_user(self):
        token = self._token("worker@example.com")
        response = self._register(token, "fid-abc")
        self.assertEqual(response.status_code, 200)
        data = response.json()["data"]
        device = self.Device.browse(data["device_id"])
        self.assertEqual(device.user_id, self.worker)
        self.assertEqual(device.target, "fid-abc")
        self.assertEqual(device.target_type, "fid")
        self.assertEqual(device.platform, "android")

    def test_register_requires_a_token(self):
        response = self.url_open(
            API + "/device/push",
            data=json.dumps({"target": "fid-abc"}),
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(response.status_code, 401)
        self.assertFalse(self.Device.search([("target", "=", "fid-abc")]))

    def test_register_rejects_an_unknown_target_type(self):
        token = self._token("worker@example.com")
        response = self._register(token, "fid-abc", target_type="apns")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error"]["code"], "INVALID_TARGET_TYPE")

    def test_register_twice_refreshes_the_same_row(self):
        token = self._token("worker@example.com")
        first = self._register(token, "fid-abc")
        device = self.Device.browse(first.json()["data"]["device_id"])
        old_stamp = device.registered_at
        second = self._register(token, "fid-abc")
        self.assertEqual(
            first.json()["data"]["device_id"], second.json()["data"]["device_id"]
        )
        self.assertEqual(len(self.Device.search([("target", "=", "fid-abc")])), 1)
        device.invalidate_recordset()
        self.assertGreaterEqual(device.registered_at, old_stamp)

    def test_register_moves_the_target_to_the_new_user_on_the_phone(self):
        self._register(self._token("worker@example.com"), "fid-abc")
        self._register(self._token("other@example.com"), "fid-abc")
        device = self.Device.search([("target", "=", "fid-abc")])
        self.assertEqual(len(device), 1)
        self.assertEqual(device.user_id, self.other_worker)

    def test_unregister_only_removes_the_callers_target(self):
        token = self._token("worker@example.com")
        self._register(token, "fid-abc")
        self._register(token, "fid-other")
        self._register(self._token("other@example.com"), "fid-foreign")
        response = self._post(
            API + "/device/push/unregister", {"target": "fid-abc"}, token
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(self.Device.search([("target", "=", "fid-abc")]))
        self.assertTrue(self.Device.search([("target", "=", "fid-other")]))
        # Another user's target is not reachable through my session.
        self._post(API + "/device/push/unregister", {"target": "fid-foreign"}, token)
        self.assertTrue(self.Device.search([("target", "=", "fid-foreign")]))


@tagged("post_install", "-at_install")
class TestFieldOperationMobilePushEvents(PushCase):
    def _messages(self, user):
        return self.Message.search([("user_id", "=", user.id)])

    def test_assignment_pushes_the_new_person_once(self):
        self._register(self._token("worker@example.com"), "fid-worker")
        job = self._new_job(
            subject="Yeni atama",
            person_ids=[(6, 0, [self.employee.id])],
        )
        messages = self._messages(self.worker)
        self.assertEqual(len(messages), 1)
        self.assertEqual(messages.state, "pending")
        self.assertEqual(messages.title, "Yeni iş atandı")
        self.assertIn("Yeni atama", messages.body)
        data = json.loads(messages.data)
        self.assertEqual(data["type"], "job")
        self.assertEqual(data["job_id"], str(job.id))
        self.assertEqual(data["event"], "assigned")
        # Saving the same record again (same people) must stay silent.
        job.write({"subject": "Başka başlık"})
        job.write({"person_ids": [(6, 0, [self.employee.id])]})
        self.assertEqual(len(self._messages(self.worker)), 1)

    def test_write_assigning_a_new_member_pushes_only_the_newcomer(self):
        self._register(self._token("worker@example.com"), "fid-worker")
        self._register(self._token("other@example.com"), "fid-other")
        job = self._new_job(person_ids=[(6, 0, [self.employee.id])])
        self.assertEqual(len(self._messages(self.worker)), 1)
        self.assertEqual(len(self._messages(self.other_worker)), 0)
        job.write({"person_ids": [(6, 0, [self.employee.id, self.other_employee.id])]})
        self.assertEqual(len(self._messages(self.worker)), 1)
        self.assertEqual(len(self._messages(self.other_worker)), 1)

    def test_cancel_pushes_the_people_on_the_job_once(self):
        self._register(self._token("worker@example.com"), "fid-worker")
        job = self._new_job(person_ids=[(6, 0, [self.employee.id])])
        job.write({"status": "cancel"})
        messages = self._messages(self.worker).filtered(
            lambda message: message.title == "İş iptal edildi"
        )
        self.assertEqual(len(messages), 1)
        self.assertEqual(json.loads(messages.data)["event"], "cancelled")
        job.action_draft()
        job.write({"status": "cancel"})
        again = self._messages(self.worker).filtered(
            lambda message: message.title == "İş iptal edildi"
        )
        self.assertEqual(len(again), 2)  # one per cancellation transition

    def test_users_without_a_device_get_no_message(self):
        self._register(self._token("worker@example.com"), "fid-worker")
        self._new_job(person_ids=[(6, 0, [self.other_employee.id])])
        self.assertFalse(self._messages(self.other_worker))

    def test_the_actor_is_not_notified_about_own_change(self):
        self._register(self._token("worker@example.com"), "fid-worker")
        job = self._new_job(person_ids=[(6, 0, [self.employee.id])])
        self.assertEqual(len(self._messages(self.worker)), 1)
        # The worker himself moves his job forward: nobody new is on it, and
        # the tap he just made must not push his own phone.
        job.with_user(self.worker).write({"status": "progress"})
        self.assertEqual(len(self._messages(self.worker)), 1)


@tagged("post_install", "-at_install")
class TestFieldOperationMobilePushSend(PushCase):
    def _device(self, user=None, target="fid-1", target_type="fid"):
        return self.Device.register(
            user or self.worker, target, target_type=target_type
        )

    def _queued(self, user=None):
        return self.Message.create(
            {
                "user_id": (user or self.worker).id,
                "title": "Test başlığı",
                "body": "Test gövdesi",
                "data": json.dumps({"type": "job", "job_id": "7"}),
            }
        )

    def _run(self, responses):
        """Run the send cron with a mocked FCM; returns the mocked ``post``."""
        posts = patch(
            "odoo.addons.field_operation_mobile_api.models.push_fcm.requests.post"
        ).start()
        self.addCleanup(patch.stopall)
        side_effects = []
        for status, payload in responses:
            response = type(
                "Response",
                (),
                {
                    "status_code": status,
                    "text": json.dumps(payload or {}),
                    "json": lambda self, _payload=payload or {}: _payload,
                },
            )()
            side_effects.append(response)
        posts.side_effect = side_effects
        with patch.object(
            type(self.env["field.operation.push.fcm"]),
            "_access_token",
            return_value="access-token",
        ):
            self.Message._cron_send()
        return posts

    def test_fid_goes_out_as_the_fid_key(self):
        device = self._device(target="fid-abc")
        message = self._queued()
        posts = self._run([(200, {})])
        posts.assert_called_once()
        args, kwargs = posts.call_args
        self.assertEqual(args[0], FCM_URL)
        self.assertEqual(kwargs["headers"]["Authorization"], "Bearer access-token")
        payload = kwargs["json"]["message"]
        self.assertEqual(payload["fid"], "fid-abc")
        self.assertNotIn("token", payload)
        self.assertEqual(payload["notification"]["title"], "Test başlığı")
        self.assertEqual(payload["notification"]["body"], "Test gövdesi")
        self.assertEqual(payload["data"], {"type": "job", "job_id": "7"})
        message.invalidate_recordset()
        self.assertEqual(message.state, "sent")
        self.assertEqual(message.attempts, 1)
        self.assertTrue(message.sent_at)
        self.assertTrue(device.exists())

    def test_legacy_registration_token_goes_out_as_the_token_key(self):
        self._device(target="legacy-token", target_type="token")
        self._queued()
        posts = self._run([(200, {})])
        payload = posts.call_args.kwargs["json"]["message"]
        self.assertEqual(payload["token"], "legacy-token")
        self.assertNotIn("fid", payload)

    def test_unregistered_target_is_forgotten(self):
        device = self._device(target="fid-gone")
        message = self._queued()
        self._run(
            [
                (
                    404,
                    {
                        "error": {
                            "status": "NOT_FOUND",
                            "message": "Requested entity was not found.",
                        }
                    },
                )
            ]
        )
        self.assertFalse(device.exists())
        message.invalidate_recordset()
        self.assertEqual(message.state, "failed")
        self.assertIn("not found", message.error)

    def test_transient_error_retries_then_gives_up(self):
        self._device()
        message = self._queued()
        with (
            patch(
                "odoo.addons.field_operation_mobile_api.models.push_fcm.requests.post"
            ) as posts,
            patch.object(
                type(self.env["field.operation.push.fcm"]),
                "_access_token",
                return_value="access-token",
            ),
        ):
            posts.return_value.status_code = 500
            posts.return_value.text = "boom"
            posts.return_value.json.return_value = {}
            for attempt in range(1, 6):
                self.Message._cron_send()
                message.invalidate_recordset()
                self.assertEqual(message.attempts, attempt)
                if attempt < 5:
                    self.assertEqual(message.state, "pending")
                else:
                    self.assertEqual(message.state, "failed")

    def test_missing_device_ends_as_skipped(self):
        message = self._queued()
        self.Message._cron_send()
        message.invalidate_recordset()
        self.assertEqual(message.state, "skipped")

    def test_missing_configuration_leaves_the_message_pending(self):
        self.env["ir.config_parameter"].sudo().set_param(SERVICE_ACCOUNT_PARAM, "")
        self._device()
        message = self._queued()
        self.Message._cron_send()
        message.invalidate_recordset()
        self.assertEqual(message.state, "pending")
        self.assertEqual(message.attempts, 1)
        self.assertIn("not configured", message.error)

    def test_service_account_can_be_a_file_path(self):
        handle, path = tempfile.mkstemp(suffix=".json")
        os.close(handle)
        self.addCleanup(os.unlink, path)
        with open(path, "w", encoding="utf-8") as stream:
            json.dump(SERVICE_ACCOUNT, stream)
        self.env["ir.config_parameter"].sudo().set_param(SERVICE_ACCOUNT_PARAM, path)
        account = self.env["field.operation.push.fcm"]._service_account()
        self.assertEqual(account["project_id"], "odoo-saha")
        # Inline JSON and the file path parse to the same account.
        self.env["ir.config_parameter"].sudo().set_param(
            SERVICE_ACCOUNT_PARAM, json.dumps(SERVICE_ACCOUNT)
        )
        inline = self.env["field.operation.push.fcm"]._service_account()
        self.assertEqual(inline["project_id"], account["project_id"])

    def test_purge_keeps_pending_and_drops_finished_rows(self):
        pending = self._queued()
        old = self._queued()
        old.write({"state": "sent"})
        old.flush_recordset()
        self.env.cr.execute(
            "UPDATE field_operation_push_message SET create_date = %s WHERE id = %s",
            (fields.Datetime.now() - timedelta(days=40), old.id),
        )
        self.Message._cron_purge()
        self.assertTrue(pending.exists())
        self.assertFalse(old.exists())
