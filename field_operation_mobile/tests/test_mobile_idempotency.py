import json
from datetime import timedelta

from odoo import fields
from odoo.tests import tagged

from .test_mobile_api import API, MobileApiCase


@tagged("post_install", "-at_install")
class TestFieldOperationMobileIdempotency(MobileApiCase):
    def _post_with_headers(self, path, payload, token, extra_headers=None):
        headers = {
            "Content-Type": "application/json",
            "Authorization": "Bearer " + token,
        }
        if extra_headers:
            headers.update(extra_headers)
        return self.url_open(path, data=json.dumps(payload), headers=headers)

    def test_replayed_form_save_is_not_executed_again(self):
        token = self._token()
        path = API + f"/forms/{self.form.id}"
        key = "queue-item-form-1"

        first = self._post_with_headers(
            path,
            {"values": {"solution": "Birinci"}},
            token,
            {"X-Client-Request-Id": key},
        )
        self.assertEqual(first.status_code, 200)
        self.assertIn("Birinci", first.json()["data"]["values"]["solution"])

        # Same key, different payload: the handler must not run a second time.
        replay = self._post_with_headers(
            path,
            {"values": {"solution": "Ikinci"}},
            token,
            {"X-Client-Request-Id": key},
        )
        self.assertEqual(replay.status_code, 200)
        self.assertIn("Birinci", replay.json()["data"]["values"]["solution"])
        self.assertNotIn("Ikinci", replay.json()["data"]["values"]["solution"])

        current = self._get(path, token).json()["data"]["values"]["solution"]
        self.assertIn("Birinci", current)
        self.assertNotIn("Ikinci", current)

    def test_replayed_status_change_is_not_executed_again(self):
        token = self._token()
        path = API + f"/jobs/{self.job.id}/status"
        key = "queue-item-status-1"

        first = self._post_with_headers(
            path,
            {"status": "progress"},
            token,
            {"X-Client-Request-Id": key},
        )
        self.assertEqual(first.status_code, 200)
        self.assertEqual(first.json()["data"]["status"], "progress")

        replay = self._post_with_headers(
            path,
            {"status": "done"},
            token,
            {"X-Client-Request-Id": key},
        )
        self.assertEqual(replay.status_code, 200)
        self.assertEqual(replay.json()["data"]["status"], "progress")

        detail = self._get(API + f"/jobs/{self.job.id}", token).json()["data"]
        self.assertEqual(detail["status"], "progress")

    def test_different_request_ids_execute_independently(self):
        token = self._token()
        path = API + f"/forms/{self.form.id}"
        self._post_with_headers(
            path,
            {"values": {"solution": "A"}},
            token,
            {"X-Client-Request-Id": "key-a"},
        )
        second = self._post_with_headers(
            path,
            {"values": {"solution": "B"}},
            token,
            {"X-Client-Request-Id": "key-b"},
        )
        self.assertEqual(second.status_code, 200)
        self.assertIn("B", second.json()["data"]["values"]["solution"])

    def test_no_request_id_keeps_legacy_behaviour(self):
        token = self._token()
        path = API + f"/forms/{self.form.id}"
        self._post_with_headers(path, {"values": {"solution": "A"}}, token)
        second = self._post_with_headers(path, {"values": {"solution": "B"}}, token)
        self.assertEqual(second.status_code, 200)
        self.assertIn("B", second.json()["data"]["values"]["solution"])

    def test_write_date_is_exposed_on_jobs_and_forms(self):
        token = self._token()
        job = self._get(API + f"/jobs/{self.job.id}", token).json()["data"]
        self.assertTrue(job["write_date"])
        form = self._get(API + f"/forms/{self.form.id}", token).json()["data"]
        self.assertTrue(form["write_date"])
        forms = self._get(API + f"/jobs/{self.job.id}/forms", token).json()["data"][
            "forms"
        ]
        self.assertTrue(forms[0]["write_date"])

    def test_stale_write_date_is_a_conflict_with_the_current_record(self):
        token = self._token()
        path = API + f"/forms/{self.form.id}"
        current = self._get(path, token).json()["data"]["write_date"]

        accepted = self._post_with_headers(
            path,
            {"values": {"solution": "X"}},
            token,
            {"X-Expected-Write-Date": current},
        )
        self.assertEqual(accepted.status_code, 200)

        stale = self._post_with_headers(
            path,
            {"values": {"solution": "Y"}},
            token,
            {"X-Expected-Write-Date": "2000-01-01 00:00:00"},
        )
        self.assertEqual(stale.status_code, 409)
        error = stale.json()["error"]
        self.assertEqual(error["code"], "CONFLICT")
        self.assertTrue(error["details"]["write_date"])
        self.assertEqual(error["details"]["current"]["id"], self.form.id)

    def test_expected_write_date_also_works_from_the_body(self):
        token = self._token()
        response = self._post_with_headers(
            API + f"/forms/{self.form.id}",
            {
                "values": {"solution": "Y"},
                "expected_write_date": "2000-01-01 00:00:00",
            },
            token,
        )
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.json()["error"]["code"], "CONFLICT")

    def test_a_conflict_is_not_cached_as_an_idempotent_response(self):
        token = self._token()
        path = API + f"/forms/{self.form.id}"
        key = "conflict-key"

        refused = self._post_with_headers(
            path,
            {"values": {"solution": "Y"}},
            token,
            {
                "X-Client-Request-Id": key,
                "X-Expected-Write-Date": "2000-01-01 00:00:00",
            },
        )
        self.assertEqual(refused.status_code, 409)

        current = self._get(path, token).json()["data"]["write_date"]
        retry = self._post_with_headers(
            path,
            {"values": {"solution": "Z"}},
            token,
            {
                "X-Client-Request-Id": key,
                "X-Expected-Write-Date": current,
            },
        )
        self.assertEqual(retry.status_code, 200)
        self.assertIn("Z", retry.json()["data"]["values"]["solution"])

    def test_request_log_is_scoped_to_the_user(self):
        Model = self.env["field.operation.mobile.request"].sudo()
        Model.search([]).unlink()
        Model.remember(self.worker, "same-key", "/x", {"a": 1})
        Model.remember(self.office, "same-key", "/x", {"a": 2})
        self.assertEqual(Model.find_payload(self.worker, "same-key"), {"a": 1})
        self.assertEqual(Model.find_payload(self.office, "same-key"), {"a": 2})
        self.assertEqual(Model.search_count([]), 2)

    def test_purge_drops_only_old_records(self):
        Model = self.env["field.operation.mobile.request"].sudo()
        Model.search([]).unlink()
        Model.remember(self.worker, "old", "/x", {"a": 1})
        Model.remember(self.worker, "new", "/x", {"a": 2})
        old = Model.search([("request_key", "=", "old")])
        self.env.cr.execute(
            "UPDATE field_operation_mobile_request SET create_date = %s WHERE id = %s",
            (fields.Datetime.now() - timedelta(days=40), old.id),
        )
        Model.purge()
        self.assertFalse(Model.search([("request_key", "=", "old")]))
        self.assertTrue(Model.search([("request_key", "=", "new")]))
