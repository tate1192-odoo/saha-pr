"""Tests for the operation-side flue report data.

Covers the report numbering, the automatic checklist and the report rendering
the values typed on the operation.
"""

from unittest.mock import patch

from odoo.tests import tagged
from odoo.tests.common import TransactionCase

CHECK_ITEMS = {
    "min_diameter",
    "clearance",
    "cap",
    "ridge",
    "integrity",
    "draft_test",
    "room_vent",
    "connection_insulation",
    "cleaned",
    "suitable",
}


@tagged("field_operation_flue", "post_install", "-at_install")
class TestFieldOperationFlue(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # The report prints in the customer language: the Turkish labels live in
        # i18n/tr.po. Activation alone does not import them, so this asks for the
        # translations too (a fresh database only ships en_US active).
        cls.env["res.lang"]._activate_and_install_lang("tr_TR")
        cls.operation_model = cls.env["field.operation"]
        cls.line_model = cls.env["field.operation.flue.line"]
        cls.check_model = cls.env["field.operation.flue.check"]
        cls.partner = cls.env["res.partner"].create({"name": "Beyaz Firin"})
        cls.contact = cls.env["res.partner"].create(
            {
                "name": "Orhan Karhan",
                "parent_id": cls.partner.id,
                "phone": "0532 222 33 44",
            }
        )
        cls.flue_type = cls.env["field.operation.type"].create(
            {"name": "Flue (test)", "type": "flue"}
        )
        cls.other_type = cls.env["field.operation.type"].create(
            {"name": "General (test)", "type": "general"}
        )

    def _operation(self, service_type=None):
        return self.operation_model.create(
            {
                "partner_id": self.partner.id,
                "service_type_id": (service_type or self.flue_type).id,
            }
        )

    def _lines(self, operation):
        return self.line_model.create(
            [
                {
                    "operation_id": operation.id,
                    "system": "hood",
                    "quantity": 2,
                    "note": "3+1 MT",
                },
                {
                    "operation_id": operation.id,
                    "system": "horizontal_duct",
                    "measure": "10 MT",
                },
                {
                    "operation_id": operation.id,
                    "system": "fan",
                    "quantity": 1,
                },
            ]
        )

    def test_01_flue_operation_gets_a_report_number(self):
        operation = self._operation()
        self.assertTrue(operation.flue_no.startswith("FLU-"), operation.flue_no)

    def test_02_other_service_types_stay_unnumbered(self):
        operation = self._operation(self.other_type)
        self.assertFalse(operation.flue_no)
        self.assertFalse(operation.flue_check_ids)

    def test_03_switching_the_service_type_fills_the_flue_page(self):
        operation = self._operation(self.other_type)
        operation.service_type_id = self.flue_type
        self.assertTrue(operation.flue_no.startswith("FLU-"), operation.flue_no)
        self.assertEqual(set(operation.flue_check_ids.mapped("item")), CHECK_ITEMS)

    def test_04_checklist_holds_the_ten_report_questions(self):
        operation = self._operation()
        checks = operation.flue_check_ids
        self.assertEqual(set(checks.mapped("item")), CHECK_ITEMS)
        self.assertEqual(checks.mapped("sequence"), list(range(1, 11)))

    def test_05_report_prints_the_flue_values(self):
        # The customer language drives the report (t-lang in the template).
        self.partner.lang = "en_US"
        operation = self._operation()
        operation.write(
            {
                "start_date": "2026-11-04 09:00:00",
                "flue_category": "cooking",
                "flue_fuel_type": "natural_gas",
                "flue_type": "single",
                "flue_structure": "metal",
                "flue_work_not_done": "Roof hatch locked.",
                "flue_next_cleaning_date": "2027-01-01",
                "contact_id": self.contact.id,
            }
        )
        self._lines(operation)
        operation.flue_check_ids.filtered(
            lambda check: check.item == "cleaned"
        ).result = "yes"

        report = self.env.ref("field_operation_flue.action_flue_report")
        self.assertEqual(report.model, "field.operation")

        html, _report_type = (
            self.env["ir.actions.report"]
            .with_context(lang="en_US")
            ._render_qweb_html(report, operation.ids)
        )
        html = html.decode() if isinstance(html, bytes) else html
        for expected in (
            "Flue Cleaning Report",
            "Beyaz Firin",
            "Orhan Karhan",
            "0532 222 33 44",
            operation.flue_no,
            "Roof hatch locked.",
            "Flue cleaned",
            "10 MT",
            "3+1 MT",
        ):
            self.assertIn(expected, html)

    @patch(
        "odoo.addons.base.models.ir_actions_report.IrActionsReport._run_wkhtmltopdf",
        return_value=b"%PDF-1.4\n% mocked by the test\n",
    )
    def test_07_report_renders_a_pdf(self, run_wkhtmltopdf):
        """The report reaches the PDF pipeline (the binary itself is mocked)."""
        operation = self._operation()
        self._lines(operation)
        report = self.env.ref("field_operation_flue.action_flue_report")
        self.assertEqual(report.report_type, "qweb-pdf")
        pdf, report_type = (
            self.env["ir.actions.report"]
            .with_context(force_report_rendering=True)
            ._render_qweb_pdf(report, operation.ids)
        )
        self.assertEqual(report_type, "pdf")
        self.assertTrue(
            pdf.startswith(b"%PDF"), "the report did not reach the PDF pipeline"
        )
        run_wkhtmltopdf.assert_called_once()

    def test_06_report_follows_the_customer_language(self):
        """A Turkish customer gets the Turkish labels shipped in i18n/tr.po."""
        self.partner.lang = "tr_TR"
        operation = self._operation()
        self._lines(operation)

        report = self.env.ref("field_operation_flue.action_flue_report")
        html, _report_type = self.env["ir.actions.report"]._render_qweb_html(
            report, operation.ids
        )
        html = html.decode() if isinstance(html, bytes) else html
        for expected in ("Baca Temizlik Raporu", "Rapor No", "Müşteri"):
            self.assertIn(expected, html)
