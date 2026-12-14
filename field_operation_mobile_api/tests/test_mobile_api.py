import base64
import hashlib
import json
from datetime import timedelta

from odoo import fields
from odoo.tests import HttpCase, tagged

API = "/api/mobile/v1"
PASSWORD = "Test-Pass-123"


class MobileApiCase(HttpCase):
    """Shared fixtures; the concrete test classes below inherit from it."""

    __test__ = False

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Odoo's own login cooldown shares the (login, IP) key space with the
        # module limiter; ten failed logins inside one test run would block the
        # successful logins of every later test. The module limiter is tested
        # on its own below.
        cls.env["ir.config_parameter"].sudo().set_param(
            "base.login_cooldown_after", "0"
        )
        cls.env["field.operation.mobile.login.attempt"].sudo().search([]).unlink()
        # A manual run against the same database may leave these behind.
        leftovers = [
            "worker@example.com",
            "other@example.com",
            "office@example.com",
            "outsider@example.com",
        ]
        stale = (
            cls.env["res.users"]
            .sudo()
            .with_context(active_test=False)
            .search([("login", "in", leftovers)])
        )
        if stale:
            # The employee row keeps the user alive; drop it first.
            cls.env["hr.employee"].sudo().with_context(active_test=False).search(
                [("user_id", "in", stale.ids)]
            ).unlink()
            stale.unlink()
        Users = cls.env["res.users"].with_context(no_reset_password=True)
        cls.worker_group = cls.env.ref("field_operation.service_group_worker")
        cls.forms_group = cls.env.ref("field_operation_forms.forms_user")
        self_group = cls.env.ref("base.group_user")
        cls.outsider = Users.create(
            {
                "name": "Yetkisiz",
                "login": "outsider@example.com",
                "email": "outsider@example.com",
                "password": PASSWORD,
                "group_ids": [(6, 0, [self_group.id])],
            }
        )
        cls.office_group = cls.env.ref("field_operation.service_group_user")
        base_group = cls.env.ref("base.group_user")

        cls.worker = Users.create(
            {
                "name": "Saha Personeli",
                "login": "worker@example.com",
                "email": "worker@example.com",
                "password": PASSWORD,
                "group_ids": [
                    (6, 0, [base_group.id, cls.worker_group.id, cls.forms_group.id])
                ],
            }
        )
        cls.other_worker = Users.create(
            {
                "name": "Diger Personel",
                "login": "other@example.com",
                "email": "other@example.com",
                "password": PASSWORD,
                "group_ids": [(6, 0, [base_group.id, cls.worker_group.id])],
            }
        )
        cls.office = Users.create(
            {
                "name": "Ofis",
                "login": "office@example.com",
                "email": "office@example.com",
                "password": PASSWORD,
                "group_ids": [
                    (6, 0, [base_group.id, cls.office_group.id, cls.forms_group.id])
                ],
            }
        )

        Employee = cls.env["hr.employee"]
        cls.employee = Employee.create(
            {"name": "Saha Personeli", "user_id": cls.worker.id}
        )
        cls.other_employee = Employee.create(
            {"name": "Diger Personel", "user_id": cls.other_worker.id}
        )

        cls.partner = cls.env["res.partner"].create(
            {"name": "Musteri A", "city": "Istanbul", "phone": "0212 000 00 00"}
        )
        Operation = cls.env["field.operation"]
        cls.job = Operation.create(
            {
                "subject": "Kendi isim",
                "partner_id": cls.partner.id,
                "person_ids": [(6, 0, [cls.employee.id])],
                "status": "planned",
                "start_date": fields.Datetime.now(),
                "user_id": False,
            }
        )
        cls.other_job = Operation.create(
            {
                "subject": "Baskasinin isi",
                "partner_id": cls.partner.id,
                "person_ids": [(6, 0, [cls.other_employee.id])],
                "status": "planned",
                "start_date": fields.Datetime.now() + timedelta(days=1),
                "user_id": cls.other_worker.id,
            }
        )
        # No assigned person: only the office rule (user_id is empty or self)
        # makes this one visible to the office user.
        cls.office_job = Operation.create(
            {
                "subject": "Ofisin isi",
                "partner_id": cls.partner.id,
                "status": "planned",
                "start_date": fields.Datetime.now() + timedelta(days=2),
                "user_id": cls.office.id,
            }
        )

        cls.form = cls.env["field.operation.forms"].create(
            {
                "subject": "Servis formu",
                "operation_id": cls.job.id,
                "customer_id": cls.partner.id,
                "person_ids": [(6, 0, [cls.employee.id])],
                "status": "new",
                "user_id": False,
            }
        )

    # helpers -------------------------------------------------------------

    def _login(self, login, password=PASSWORD):
        response = self.url_open(
            API + "/auth/login",
            data=json.dumps({"login": login, "password": password}),
            headers={"Content-Type": "application/json"},
        )
        return response

    def _token(self, login="worker@example.com"):
        return self._login(login).json()["data"]["access_token"]

    def _get(self, path, token):
        return self.url_open(path, headers={"Authorization": "Bearer " + token})

    def _post(self, path, payload, token):
        return self.url_open(
            path,
            data=json.dumps(payload),
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer " + token,
            },
        )

    # tests ---------------------------------------------------------------
    # (defined in the subclasses below)


@tagged("post_install", "-at_install")
class TestFieldOperationMobileApi(MobileApiCase):
    def test_login_issues_tokens_and_stores_only_hashes(self):
        response = self._login("worker@example.com")
        self.assertEqual(response.status_code, 200)
        data = response.json()["data"]
        self.assertEqual(data["user"]["id"], self.worker.id)
        self.assertEqual(data["user"]["role"], "worker")
        self.assertEqual(data["user"]["employee_id"], self.employee.id)

        raw = data["access_token"]
        Token = self.env["field.operation.mobile.token"]
        self.assertFalse(Token.search([("token_hash", "=", raw)]))
        record = Token.search(
            [("token_hash", "=", hashlib.sha256(raw.encode()).hexdigest())]
        )
        self.assertEqual(len(record), 1)
        self.assertEqual(record.user_id, self.worker)

    def test_login_rejects_wrong_password(self):
        response = self._login("bad-password@example.com", "yanlis")
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["error"]["code"], "INVALID_CREDENTIALS")

    def test_login_is_rate_limited(self):
        attempts = self.env["field.operation.mobile.login.attempt"].sudo()
        for _index in range(10):
            attempts.register("limited@example.com", "127.0.0.1", False)
        self.assertTrue(attempts.is_limited("limited@example.com", "127.0.0.1"))
        response = self._login("limited@example.com", "yanlis")
        self.assertEqual(response.status_code, 429)
        self.assertEqual(response.json()["error"]["code"], "TOO_MANY_ATTEMPTS")

    def test_worker_only_sees_own_jobs(self):
        payload = self._get(API + "/jobs", self._token()).json()["data"]
        ids = [job["id"] for job in payload["jobs"]]
        self.assertIn(self.job.id, ids)
        self.assertNotIn(self.other_job.id, ids)
        self.assertEqual(payload["pagination"]["total"], 1)

    def test_office_user_follows_the_office_rule(self):
        payload = self._get(API + "/jobs", self._token("office@example.com"))
        payload = payload.json()["data"]
        ids = [job["id"] for job in payload["jobs"]]
        # Office users read unassigned jobs and their own, not another
        # worker's job: that is the core rule, the API must not widen it.
        self.assertIn(self.job.id, ids)
        self.assertIn(self.office_job.id, ids)
        self.assertNotIn(self.other_job.id, ids)

    def test_foreign_job_detail_is_forbidden(self):
        response = self._get(API + f"/jobs/{self.other_job.id}", self._token())
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json()["error"]["code"], "FORBIDDEN")

    def test_status_progress_then_done(self):
        token = self._token()
        path = API + f"/jobs/{self.job.id}/status"
        response = self._post(path, {"status": "progress"}, token)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["data"]["status"], "progress")
        response = self._post(path, {"status": "done"}, token)
        self.assertEqual(response.json()["data"]["status"], "done")
        self.assertEqual(self.job.status, "done")

    def test_closed_job_cannot_be_reopened_from_mobile(self):
        self.job.write({"status": "done"})
        response = self._post(
            API + f"/jobs/{self.job.id}/status", {"status": "progress"}, self._token()
        )
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.json()["error"]["code"], "INVALID_TRANSITION")

    def test_refresh_token_rotates(self):
        data = self._login("worker@example.com").json()["data"]
        response = self.url_open(
            API + "/auth/refresh",
            data=json.dumps({"refresh_token": data["refresh_token"]}),
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotEqual(
            response.json()["data"]["refresh_token"], data["refresh_token"]
        )

        again = self.url_open(
            API + "/auth/refresh",
            data=json.dumps({"refresh_token": data["refresh_token"]}),
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(again.status_code, 401)

    def test_user_without_field_group_gets_a_readable_403(self):
        token = self._token("outsider@example.com")
        response = self._get(API + "/jobs", token)
        self.assertEqual(response.status_code, 403)
        payload = response.json()
        self.assertEqual(payload["error"]["code"], "NO_ACCESS")
        self.assertIn("Service/Field Worker", payload["error"]["message"])

    def test_missing_token_is_unauthorized(self):
        response = self._get(API + "/jobs", "")
        self.assertEqual(response.status_code, 401)


@tagged("post_install", "-at_install")
class TestFieldOperationMobileMeta(MobileApiCase):
    def test_job_schema_hides_the_price_from_workers(self):
        payload = self._get(API + "/meta/jobs", self._token()).json()["data"]
        names = [field["name"] for field in payload["fields"]]
        self.assertNotIn("service_price", names)
        self.assertIn("subject", names)

    def test_job_schema_shows_the_price_to_the_office(self):
        payload = self._get(
            API + "/meta/jobs", self._token("office@example.com")
        ).json()["data"]
        names = [field["name"] for field in payload["fields"]]
        self.assertIn("service_price", names)

    def test_lookup_only_answers_whitelisted_models(self):
        response = self._get(API + "/meta/lookup?model=res.users&q=a", self._token())
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["data"]["records"], [])

        response = self._get(
            API + "/meta/lookup?model=product.product&q=", self._token()
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("records", response.json()["data"])

    def test_form_schema_matches_the_installed_extensions(self):
        payload = self._get(API + "/meta/forms", self._token()).json()["data"]
        names = [field["name"] for field in payload["fields"]]
        self.assertIn("customer_id", names)
        self.assertIn("solution", names)
        # No service type asked for, so no extension fields and no line block.
        self.assertIsNone(payload["lines"])


@tagged("post_install", "-at_install")
class TestFieldOperationMobileFormFlow(MobileApiCase):
    def test_form_detail_returns_schema_and_values(self):
        payload = self._get(API + f"/forms/{self.form.id}", self._token()).json()[
            "data"
        ]
        self.assertEqual(payload["id"], self.form.id)
        self.assertEqual(payload["status"], "new")
        self.assertFalse(payload["signed"])
        self.assertIn("solution", [field["name"] for field in payload["fields"]])
        self.assertIsNone(payload["lines"])

    def test_worker_fills_and_completes_the_form(self):
        token = self._token()
        path = API + f"/forms/{self.form.id}"

        saved = self._post(
            path,
            {
                "values": {
                    "description": "Filtre degisimi yapildi",
                    "solution": "Sorun kalmadi",
                    "customer_id": {"id": self.partner.id},
                    # Not in the whitelist: must be ignored, not written.
                    "status": "done",
                }
            },
            token,
        )
        self.assertEqual(saved.status_code, 200)
        values = saved.json()["data"]["values"]
        # Odoo's html sanitizer wraps bare text in a paragraph.
        self.assertIn("Sorun kalmadi", values["solution"])
        self.assertEqual(self.form.status, "new")
        self.assertIn("Sorun kalmadi", self.form.solution)

        image = base64.b64encode(b"fake-png-bytes").decode()
        for kind, name in (("customer", "Musteri A"), ("staff", "Saha Personeli")):
            response = self._post(
                path + "/signature",
                {"kind": kind, "name": name, "image": image},
                token,
            )
            self.assertEqual(response.status_code, 200)
        self.assertTrue(self.form.signed)

        completed = self._post(path + "/complete", {}, token)
        self.assertEqual(completed.status_code, 200)
        self.assertEqual(completed.json()["data"]["status"], "completed")
        self.assertEqual(self.form.status, "completed")

    def test_complete_without_signatures_is_refused(self):
        response = self._post(
            API + f"/forms/{self.form.id}/complete", {}, self._token()
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error"]["code"], "SIGNATURE_REQUIRED")

    def test_invalid_signature_payload_is_refused(self):
        response = self._post(
            API + f"/forms/{self.form.id}/signature",
            {"kind": "staff", "name": "X", "image": "not-base64!!"},
            self._token(),
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error"]["code"], "INVALID_IMAGE")
