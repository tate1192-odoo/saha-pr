import json

from odoo import fields
from odoo.tests import tagged

from .test_mobile_api import API, MobileApiCase


@tagged("post_install", "-at_install")
class TestFieldOperationMobileJobSchema(MobileApiCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.pest_type = cls.env["field.operation.type"].create(
            {"name": "Pest Control Test", "type": "pest"}
        )
        cls.grease_type = cls.env["field.operation.type"].create(
            {"name": "Grease Duct Test", "type": "grease_duct"}
        )
        cls.product = cls.env["product.product"].create(
            {"name": "Biyosidal Test", "type": "consu"}
        )
        cls.pest_job = cls.env["field.operation"].create(
            {
                "subject": "Pest isi",
                "partner_id": cls.partner.id,
                "person_ids": [(6, 0, [cls.employee.id])],
                "status": "planned",
                "service_type_id": cls.pest_type.id,
                "start_date": fields.Datetime.now(),
                "user_id": False,
            }
        )
        cls.grease_job = cls.env["field.operation"].create(
            {
                "subject": "Baca isi",
                "partner_id": cls.partner.id,
                "person_ids": [(6, 0, [cls.employee.id])],
                "status": "planned",
                "service_type_id": cls.grease_type.id,
                "start_date": fields.Datetime.now(),
                "user_id": False,
            }
        )

    def _headers(self, token, request_id=None):
        headers = {
            "Content-Type": "application/json",
            "Authorization": "Bearer " + token,
        }
        if request_id:
            headers["X-Client-Request-Id"] = request_id
        return headers

    def test_job_detail_schema_follows_the_service_type(self):
        response = self._get(API + f"/jobs/{self.pest_job.id}", self._token())
        payload = response.json()["data"]
        names = [field["name"] for field in payload["fields"]]
        self.assertEqual(payload["service_type"], "pest")
        self.assertIn("hygiene", names)
        self.assertIn("application_method", names)
        self.assertNotIn("grease_access_status", names)
        # Machine fields are not tied to a type: the addon is installed here.
        self.assertIn("machine_fault", names)
        self.assertIn("hygiene", payload["values"])
        self.assertFalse(payload["values"]["hygiene"])
        self.assertEqual(
            [block["field"] for block in payload["lines"]], ["pesticide_ids"]
        )
        line_block = payload["lines"][0]
        self.assertIn("product_id", [spec["name"] for spec in line_block["fields"]])

        other = self._get(API + f"/jobs/{self.grease_job.id}", self._token()).json()[
            "data"
        ]
        other_names = [field["name"] for field in other["fields"]]
        self.assertIn("grease_access_status", other_names)
        self.assertNotIn("hygiene", other_names)
        self.assertEqual(
            [block["field"] for block in other["lines"]], ["grease_duct_ids"]
        )

    def test_job_without_service_type_has_no_extension_block(self):
        payload = self._get(API + f"/jobs/{self.job.id}", self._token()).json()["data"]
        names = [field["name"] for field in payload["fields"]]
        self.assertNotIn("hygiene", names)
        self.assertNotIn("grease_access_status", names)
        self.assertNotIn("pest_type_ids", names)
        self.assertEqual(payload["lines"], [])

    def test_meta_jobs_type_block(self):
        payload = self._get(API + "/meta/jobs?type=pest", self._token()).json()["data"]
        names = [field["name"] for field in payload["fields"]]
        self.assertIn("hygiene", names)
        self.assertEqual(payload["lines"][0]["field"], "pesticide_ids")
        self.assertIn(
            "product_id", [spec["name"] for spec in payload["lines"][0]["fields"]]
        )

    def test_worker_fills_pest_fields_and_pesticide_lines(self):
        token = self._token()
        saved = self._post(
            API + f"/jobs/{self.pest_job.id}",
            {
                "values": {
                    "hygiene": True,
                    "application_method": "Puskurtme",
                    # Not writable: status has its own endpoint, the customer
                    # belongs to the office.
                    "status": "done",
                    "partner_id": {"id": self.office.id},
                },
                "lines": [
                    {
                        "field": "pesticide_ids",
                        "records": [
                            {
                                "product_id": {"id": self.product.id},
                                "product_qty": 2.5,
                                "used_equipment": "Pulverizator",
                            }
                        ],
                    }
                ],
            },
            token,
        )
        self.assertEqual(saved.status_code, 200)
        data = saved.json()["data"]
        self.assertTrue(data["values"]["hygiene"])
        self.assertEqual(data["values"]["application_method"], "Puskurtme")
        self.assertEqual(self.pest_job.status, "planned")
        self.assertEqual(self.pest_job.partner_id, self.partner)
        self.assertEqual(len(self.pest_job.pesticide_ids), 1)
        line = self.pest_job.pesticide_ids
        self.assertEqual(line.product_id, self.product)
        self.assertEqual(line.product_qty, 2.5)
        self.assertEqual(line.used_equipment, "Pulverizator")
        self.assertEqual(data["lines"][0]["records"][0]["product_qty"], 2.5)

    def test_worker_updates_existing_pesticide_line_in_place(self):
        line = self.env["field.operation.pesticide"].create(
            {
                "operation_id": self.pest_job.id,
                "product_id": self.product.id,
                "product_qty": 1.0,
            }
        )
        response = self._post(
            API + f"/jobs/{self.pest_job.id}",
            {
                "lines": [
                    {
                        "field": "pesticide_ids",
                        "records": [{"id": line.id, "product_qty": 3.5}],
                    }
                ]
            },
            self._token(),
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(line.product_qty, 3.5)
        self.assertEqual(len(self.pest_job.pesticide_ids), 1)

    def test_worker_writes_solution_and_only_writable_base_fields(self):
        response = self._post(
            API + f"/jobs/{self.job.id}",
            {
                "values": {
                    "solution": "Filtre degistirildi",
                    "description": "Yeni aciklama",
                    "start_date": "2020-01-01 00:00:00",
                    "name": "HACK-001",
                    "signed": True,
                }
            },
            self._token(),
        )
        self.assertEqual(response.status_code, 200)
        self.job.invalidate_recordset()
        self.assertIn("Filtre degistirildi", self.job.solution)
        self.assertIn("Yeni aciklama", self.job.description)
        self.assertNotIn("HACK", self.job.name or "")
        self.assertNotEqual(
            fields.Datetime.to_string(self.job.start_date), "2020-01-01 00:00:00"
        )
        self.assertFalse(self.job.signed)

    def test_machine_fields_are_visible_and_writable_when_installed(self):
        detail = self._get(API + f"/jobs/{self.job.id}", self._token()).json()["data"]
        names = [field["name"] for field in detail["fields"]]
        self.assertIn("alarm_number", names)
        self.assertIn("machine_fault", names)
        response = self._post(
            API + f"/jobs/{self.job.id}",
            {"values": {"alarm_number": "A-12", "machine_fault": "Motor arizasi"}},
            self._token(),
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.job.alarm_number, "A-12")
        self.assertEqual(self.job.machine_fault, "Motor arizasi")

    def test_foreign_job_save_is_forbidden(self):
        response = self._post(
            API + f"/jobs/{self.other_job.id}",
            {"values": {"solution": "x"}},
            self._token(),
        )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json()["error"]["code"], "FORBIDDEN")

    def test_closed_job_save_is_refused(self):
        self.job.write({"status": "done"})
        response = self._post(
            API + f"/jobs/{self.job.id}",
            {"values": {"solution": "x"}},
            self._token(),
        )
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.json()["error"]["code"], "INVALID_TRANSITION")

    def test_conflicting_write_date_returns_409_with_current_job(self):
        token = self._token()
        response = self.url_open(
            API + f"/jobs/{self.job.id}",
            data=json.dumps({"values": {"solution": "Benimki"}}),
            headers={
                **self._headers(token),
                "X-Expected-Write-Date": "2000-01-01 00:00:00",
            },
        )
        self.assertEqual(response.status_code, 409)
        payload = response.json()
        self.assertEqual(payload["error"]["code"], "CONFLICT")
        self.assertEqual(payload["error"]["details"]["current"]["id"], self.job.id)
        self.assertIn("solution", payload["error"]["details"]["current"]["values"])

        current = self._get(API + f"/jobs/{self.job.id}", token).json()["data"][
            "write_date"
        ]
        accepted = self.url_open(
            API + f"/jobs/{self.job.id}",
            data=json.dumps({"values": {"solution": "Benimki"}}),
            headers={
                **self._headers(token),
                "X-Expected-Write-Date": current,
            },
        )
        self.assertEqual(accepted.status_code, 200)

    def test_line_create_is_idempotent_with_client_request_id(self):
        token = self._token()
        body = {
            "lines": [
                {
                    "field": "pesticide_ids",
                    "records": [
                        {"product_id": {"id": self.product.id}, "product_qty": 1}
                    ],
                }
            ]
        }
        path = API + f"/jobs/{self.pest_job.id}"
        first = self.url_open(
            path, data=json.dumps(body), headers=self._headers(token, "job-save-1")
        )
        second = self.url_open(
            path, data=json.dumps(body), headers=self._headers(token, "job-save-1")
        )
        self.assertEqual(first.status_code, 200)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(first.json(), second.json())
        self.assertEqual(len(self.pest_job.pesticide_ids), 1)
