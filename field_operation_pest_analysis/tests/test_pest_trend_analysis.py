"""Regression tests for the pest control trend analysis.

Each test pins a decision the analysis relies on:
* only pest services of the selected period are counted; cancelled ones are
  optional and never silently included;
* a service with two pest types counts once under each type, so the type rows
  are not comparable with the service total - the total is reported separately;
* a quiet period still shows as zero, so a trend line has no holes;
* a pest type left empty is visible as an unclassified bucket instead of
  disappearing from the report;
* recurrence is computed per customer inside the period, and history before
  the period decides whether a customer is new or returning;
* pesticide consumption only sums lines whose operation belongs to the period
  and only lines of pest services;
* the PDF report renders with real data, not only on install.
"""

from datetime import date

from lxml import etree

from odoo import fields
from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase, tagged
from odoo.tools.safe_eval import safe_eval


@tagged("field_operation_pest_analysis", "post_install", "-at_install")
class TestPestTrendAnalysis(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.company.partner_id.tz = "UTC"
        cls.team = cls.env["field.operation.team"].create({"name": "Pest Team"})
        cls.pest_type = cls.env["field.operation.type"].create(
            {"name": "Pest Control", "type": "pest"}
        )
        cls.general_type = cls.env["field.operation.type"].create(
            {"name": "General Service", "type": "general"}
        )
        cls.fare = cls.env["field.operation.pest.type"].create({"name": "Fare"})
        cls.sinek = cls.env["field.operation.pest.type"].create({"name": "Sinek"})
        cls.customer_a = cls.env["res.partner"].create(
            {"name": "Customer A", "city": "Kadikoy"}
        )
        cls.customer_b = cls.env["res.partner"].create(
            {"name": "Customer B", "city": "Besiktas"}
        )
        cls.customer_c = cls.env["res.partner"].create(
            {"name": "Customer C", "city": "Sisli"}
        )
        cls.product_a = cls.env["product.product"].create({"name": "Pesticide A"})
        cls.product_b = cls.env["product.product"].create({"name": "Pesticide B"})

    def _operation(self, **vals):
        values = {
            "subject": "Pest Service",
            "team_id": self.team.id,
            "service_type_id": self.pest_type.id,
            "partner_id": self.customer_a.id,
        }
        values.update(vals)
        return self.env["field.operation"].create(values)

    def _wizard(self, date_from, date_to, **vals):
        values = {"date_from": date_from, "date_to": date_to}
        values.update(vals)
        return self.env["field.operation.pest.trend.wizard"].create(values)

    # ------------------------------------------------------------------ scope
    def test_01_scope_is_pest_services_of_the_period(self):
        self._operation(
            start_date="2026-10-10 08:00:00",
            pest_type_ids=[(6, 0, self.fare.ids)],
        )
        self._operation(
            start_date="2026-10-11 08:00:00",
            service_type_id=self.general_type.id,
        )
        self._operation(start_date="2026-10-12 08:00:00", status="cancel")
        self._operation(start_date="2026-09-30 08:00:00")

        wizard = self._wizard(date(2026, 10, 1), date(2026, 10, 31))
        self.assertEqual(wizard.operation_count, 1)

        wizard.include_cancelled = True
        self.assertEqual(wizard.operation_count, 2)

    # ----------------------------------------------------------------- matrix
    def test_02_period_matrix_counts_services_per_type(self):
        self._operation(
            start_date="2026-01-10 08:00:00",
            pest_type_ids=[(6, 0, self.fare.ids)],
        )
        self._operation(
            start_date="2026-02-10 08:00:00",
            pest_type_ids=[(6, 0, self.fare.ids)],
        )
        self._operation(
            start_date="2026-02-11 08:00:00",
            pest_type_ids=[(6, 0, self.sinek.ids)],
        )
        self._operation(
            start_date="2026-03-05 08:00:00",
            pest_type_ids=[(6, 0, (self.fare | self.sinek).ids)],
        )
        # A service without a pest type: counted in the total, absent from the
        # type breakdown, and reported as an unclassified bucket.
        self._operation(start_date="2026-03-06 08:00:00")

        data = self._wizard(date(2026, 1, 1), date(2026, 3, 31))._get_trend_data()
        self.assertEqual(
            [period["key"] for period in data["periods"]],
            ["2026-01", "2026-02", "2026-03"],
        )
        self.assertEqual([period["total"] for period in data["periods"]], [1, 2, 2])
        types = {row["name"]: row for row in data["types"]}
        self.assertEqual(types["Fare"]["total"], 3)
        self.assertEqual(types["Fare"]["counts"]["2026-01"], 1)
        self.assertEqual(types["Sinek"]["total"], 2)
        self.assertEqual(data["totals"]["services"], 5)
        self.assertEqual(data["totals"]["typed"], 5)
        self.assertEqual(data["quality"]["unclassified"], 1)

    def test_03_quiet_periods_are_kept_as_zero(self):
        self._operation(start_date="2026-01-10 08:00:00")
        data = self._wizard(
            date(2026, 1, 1), date(2026, 3, 31), group_by="quarter"
        )._get_trend_data()
        self.assertEqual(
            [period["key"] for period in data["periods"]],
            ["2026-Q1"],
        )
        data = self._wizard(
            date(2026, 1, 1), date(2026, 6, 30), group_by="quarter"
        )._get_trend_data()
        self.assertEqual([period["total"] for period in data["periods"]], [1, 0])
        self.assertEqual(data["periods"][1]["label"], "Q2 2026")

    # ------------------------------------------------------------- recurrence
    def test_04_recurrence_is_per_customer(self):
        # Customer A: two services in October.
        self._operation(start_date="2026-10-01 08:00:00", partner_id=self.customer_a.id)
        self._operation(start_date="2026-10-20 08:00:00", partner_id=self.customer_a.id)
        # Customer B: one service in October, history in September.
        self._operation(start_date="2026-09-01 08:00:00", partner_id=self.customer_b.id)
        self._operation(start_date="2026-10-05 08:00:00", partner_id=self.customer_b.id)
        # Customer C: only in October.
        self._operation(start_date="2026-10-07 08:00:00", partner_id=self.customer_c.id)

        recurrence = self._wizard(
            date(2026, 10, 1), date(2026, 10, 31)
        )._get_trend_data()["recurrence"]
        self.assertEqual(recurrence["customers"], 3)
        self.assertEqual(recurrence["repeat_customers"], 1)
        self.assertAlmostEqual(recurrence["repeat_rate"], 33.3, places=1)
        self.assertEqual(recurrence["returning_customers"], 1)
        self.assertEqual(recurrence["new_customers"], 2)
        self.assertAlmostEqual(recurrence["avg_gap_days"], 19.0, places=1)
        first = recurrence["top_partners"][0]
        self.assertEqual(first["name"], self.customer_a.display_name)
        self.assertEqual(first["services"], 2)
        self.assertFalse(first["returning"])

    # -------------------------------------------------------------- pesticide
    def test_05_pesticide_consumption_per_product(self):
        self._operation(
            start_date="2026-10-05 08:00:00",
            pesticide_ids=[
                (0, 0, {"product_id": self.product_a.id, "product_qty": 2.0}),
                (0, 0, {"product_id": self.product_a.id, "product_qty": 3.0}),
                (0, 0, {"product_id": self.product_b.id, "product_qty": 1.5}),
            ],
        )
        self._operation(
            start_date="2026-11-05 08:00:00",
            pesticide_ids=[
                (0, 0, {"product_id": self.product_a.id, "product_qty": 10.0})
            ],
        )
        self._operation(
            start_date="2026-10-06 08:00:00",
            service_type_id=self.general_type.id,
            pesticide_ids=[
                (0, 0, {"product_id": self.product_a.id, "product_qty": 7.0})
            ],
        )

        data = self._wizard(date(2026, 10, 1), date(2026, 10, 31))._get_trend_data()
        products = {row["name"]: row for row in data["pesticides"]["products"]}
        self.assertAlmostEqual(products["Pesticide A"]["qty"], 5.0)
        self.assertEqual(products["Pesticide A"]["lines"], 2)
        self.assertAlmostEqual(products["Pesticide B"]["qty"], 1.5)
        self.assertEqual(data["pesticides"]["lines"], 3)

    def test_06_pesticide_line_follows_the_operation_date(self):
        operation = self._operation(start_date="2026-10-10 08:00:00")
        line = self.env["field.operation.pesticide"].create(
            {
                "operation_id": operation.id,
                "product_id": self.product_a.id,
                "product_qty": 1.0,
            }
        )
        self.assertEqual(line.report_date, date(2026, 10, 10))
        self.assertEqual(line.team_id, self.team)

        operation.write({"start_date": "2026-11-15 08:00:00"})
        self.assertEqual(
            line.report_date,
            date(2026, 11, 15),
            "the analysis date of a pesticide line must follow the operation",
        )

    # ------------------------------------------------------------------ views
    def test_07_analysis_action_is_pest_scoped(self):
        action = self.env.ref(
            "field_operation_pest_analysis.action_field_operation_pest_analysis"
        )
        self.assertEqual(action.res_model, "field.operation")
        self.assertIn("service_type_id.type", action.domain)

        pivot = self.env.ref(
            "field_operation_pest_analysis.view_field_operation_pest_pivot"
        )
        names = [
            node.get("name") for node in etree.fromstring(pivot.arch).iter("field")
        ]
        self.assertIn("pest_type_ids", names)
        mapped = action.view_ids.filtered(lambda view: view.view_mode == "pivot")
        self.assertEqual(mapped.view_id, pivot)

        quality = self.env.ref(
            "field_operation_pest_analysis.action_field_operation_pest_analysis_quality"
        )
        self.assertIn("pest_type_ids", quality.domain)

    def test_08_trend_report_renders(self):
        self._operation(
            start_date="2026-10-10 08:00:00",
            pest_type_ids=[(6, 0, self.fare.ids)],
            pesticide_ids=[
                (0, 0, {"product_id": self.product_a.id, "product_qty": 2.0})
            ],
        )
        wizard = self._wizard(date(2026, 10, 1), date(2026, 10, 31))
        html, report_type = self.env["ir.actions.report"]._render_qweb_html(
            "field_operation_pest_analysis.pest_trend_report", wizard.ids
        )
        self.assertEqual(report_type, "html")
        self.assertIn(b"Pest Control Trend Report", html)
        self.assertIn(self.fare.name.encode(), html)

    # -------------------------------------------------------------- defaults
    def test_09_default_period_covers_twelve_months(self):
        wizard = self.env["field.operation.pest.trend.wizard"].create({})
        self.assertEqual(
            wizard.date_to,
            fields.Date.context_today(wizard),
        )
        self.assertEqual(len(wizard._period_keys()), 12)

    def test_10_reversed_period_is_rejected(self):
        with self.assertRaises(ValidationError):
            self._wizard(date(2026, 11, 1), date(2026, 10, 1))

    def test_11_analysis_uses_builtin_count_measure(self):
        action = self.env.ref(
            "field_operation_pest_analysis.action_field_operation_pest_analysis"
        )
        context = safe_eval(action.context)
        self.assertEqual(
            context["pivot_measures"], ["pesticide_line_count", "__count__"]
        )
        self.assertEqual(context["graph_measure"], "__count__")
        self.assertEqual(
            context["graph_groupbys"], ["report_date:month", "pest_type_ids"]
        )

        pivot = self.env.ref(
            "field_operation_pest_analysis.view_field_operation_pest_pivot"
        )
        pivot_arch = etree.fromstring(pivot.arch)
        self.assertEqual(pivot_arch.get("display_quantity"), "1")
        for view_xmlid in (
            "view_field_operation_pest_pivot",
            "view_field_operation_pest_graph",
        ):
            view = self.env.ref(f"field_operation_pest_analysis.{view_xmlid}")
            measure_names = [
                node.get("name")
                for node in etree.fromstring(view.arch).iter("field")
                if node.get("type") == "measure"
            ]
            self.assertNotIn("id", measure_names)

    def test_12_quarter_periods_cover_partial_bounds(self):
        self._operation(start_date="2026-02-20 08:00:00")
        self._operation(start_date="2026-04-10 08:00:00")
        data = self._wizard(
            date(2026, 2, 15), date(2026, 4, 15), group_by="quarter"
        )._get_trend_data()
        self.assertEqual(
            [period["key"] for period in data["periods"]],
            ["2026-Q1", "2026-Q2"],
        )
        self.assertEqual([period["total"] for period in data["periods"]], [1, 1])
        self.assertEqual(data["totals"]["services"], 2)

    def test_13_analysis_actions_are_read_only(self):
        cases = (
            (
                "action_field_operation_pest_analysis",
                "view_field_operation_pest_analysis_list",
            ),
            (
                "action_field_operation_pesticide_analysis",
                "view_field_operation_pesticide_analysis_list",
            ),
            (
                "action_field_operation_pest_analysis_quality",
                "view_field_operation_pest_analysis_list",
            ),
        )
        for action_xmlid, list_xmlid in cases:
            action = self.env.ref(f"field_operation_pest_analysis.{action_xmlid}")
            form = action.view_ids.filtered(
                lambda view: view.view_mode == "form"
            ).view_id
            self.assertTrue(form, f"Missing read-only form for {action_xmlid}")
            list_view = self.env.ref(f"field_operation_pest_analysis.{list_xmlid}")
            for view in (form, list_view):
                if view == form:
                    arch = self.env[view.model].get_view(
                        view_id=view.id, view_type="form"
                    )["arch"]
                else:
                    arch = view.arch
                root = etree.fromstring(arch)
                self.assertEqual(root.get("create"), "0")
                self.assertEqual(root.get("edit"), "0")
                self.assertEqual(root.get("delete"), "0")
                self.assertFalse(
                    root.xpath(".//button"),
                    f"{view.name} must not expose state-changing buttons",
                )

    def test_14_pesticide_consumption_separates_line_uoms(self):
        milliliter = self.env.ref("uom.product_uom_milliliter")
        litre = self.env.ref("uom.product_uom_litre")
        operation = self._operation(start_date="2026-10-10 08:00:00")
        self.product_a.uom_id = milliliter
        self.env["field.operation.pesticide"].create(
            {
                "operation_id": operation.id,
                "product_id": self.product_a.id,
                "product_qty": 500.0,
            }
        )
        self.product_a.uom_id = litre
        self.env["field.operation.pesticide"].create(
            {
                "operation_id": operation.id,
                "product_id": self.product_a.id,
                "product_qty": 1.0,
            }
        )

        data = self._wizard(date(2026, 10, 1), date(2026, 10, 31))._get_trend_data()
        rows = data["pesticides"]["products"]
        self.assertEqual(len(rows), 2)
        by_uom = {row["uom"]: row for row in rows}
        self.assertEqual(by_uom[milliliter.name]["qty"], 500.0)
        self.assertEqual(by_uom[milliliter.name]["lines"], 1)
        self.assertEqual(by_uom[litre.name]["qty"], 1.0)
        self.assertEqual(by_uom[litre.name]["lines"], 1)

    def test_15_consumption_views_separate_uoms(self):
        list_view = self.env.ref(
            "field_operation_pest_analysis.view_field_operation_pesticide_analysis_list"
        )
        quantity_node = next(
            node
            for node in etree.fromstring(list_view.arch).iter("field")
            if node.get("name") == "product_qty"
        )
        self.assertIsNone(quantity_node.get("sum"))

        pivot = self.env.ref(
            "field_operation_pest_analysis."
            "view_field_operation_pesticide_analysis_pivot"
        )
        pivot_arch = etree.fromstring(pivot.arch)
        self.assertEqual(pivot_arch.get("js_class"), "pest_pesticide_pivot")
        row_names = [
            node.get("name")
            for node in pivot_arch.iter("field")
            if node.get("type") == "row"
        ]
        self.assertEqual(row_names, ["product_id", "product_uom"])

        action = self.env.ref(
            "field_operation_pest_analysis.action_field_operation_pesticide_analysis"
        )
        context = safe_eval(action.context)
        self.assertEqual(context["pivot_row_groupby"], ["product_id", "product_uom"])
        self.assertEqual(
            context["graph_groupbys"],
            ["report_date:month", "product_id", "product_uom"],
        )
        for view_xmlid in (
            "view_field_operation_pest_pivot",
            "view_field_operation_pest_graph",
            "view_field_operation_pesticide_analysis_pivot",
            "view_field_operation_pesticide_analysis_graph",
        ):
            view = self.env.ref(f"field_operation_pest_analysis.{view_xmlid}")
            self.assertEqual(
                etree.fromstring(view.arch).get("sample"),
                "0",
                f"{view_xmlid} must not show synthetic sample data",
            )

    def test_16_pest_views_do_not_replace_core_defaults(self):
        view_model = self.env["ir.ui.view"]
        self.assertEqual(
            view_model.default_view("field.operation", "pivot"),
            self.env.ref("field_operation.view_field_operation_pivot").id,
        )
        self.assertEqual(
            view_model.default_view("field.operation", "graph"),
            self.env.ref("field_operation.view_field_operation_graph").id,
        )

    def test_17_pesticide_action_binds_each_view_type(self):
        action = self.env.ref(
            "field_operation_pest_analysis.action_field_operation_pesticide_analysis"
        )
        expected = {
            "list": self.env.ref(
                "field_operation_pest_analysis."
                "view_field_operation_pesticide_analysis_list"
            ),
            "pivot": self.env.ref(
                "field_operation_pest_analysis."
                "view_field_operation_pesticide_analysis_pivot"
            ),
            "graph": self.env.ref(
                "field_operation_pest_analysis."
                "view_field_operation_pesticide_analysis_graph"
            ),
            "form": self.env.ref(
                "field_operation_pest_analysis."
                "view_field_operation_pesticide_analysis_form"
            ),
        }
        self.assertEqual(
            {view.view_mode: view.view_id for view in action.view_ids},
            expected,
        )

    def test_18_services_without_partner_are_reported_separately(self):
        self._operation(
            start_date="2026-10-10 08:00:00",
            partner_id=False,
        )
        data = self._wizard(date(2026, 10, 1), date(2026, 10, 31))._get_trend_data()
        recurrence = data["recurrence"]
        self.assertEqual(data["totals"]["services"], 1)
        self.assertEqual(recurrence["customers"], 0)
        self.assertEqual(recurrence["without_partner"], 1)
        self.assertEqual(recurrence["top_partners"], [])
