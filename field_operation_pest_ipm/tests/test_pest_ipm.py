"""Tests for the pest control IPM layer.

Each test pins a decision the IPM analysis relies on:
* stations get a unique sequence reference and their QR payload follows the name;
* station position stays inside the floor plan percentages;
* the over-threshold flag is stored and compares the count with the threshold
  snapshotted when the detection was recorded;
* detections keep the site, customer and company of their station and reject
  non-pest services;
* pest types form a two-level hierarchy whose subtypes roll up under the parent;
* the IPM trend wizard zero-fills quiet periods, groups by quarter, filters by
  customer, site and pest type (parent includes subtypes), builds customer and
  location rows, and renders its HTML report with real data;
* worker users have no IPM access, sites with stations cannot be deleted and
  archived site names can be reused;
* CAPA actions keep a CAPA- sequence reference, enforce site/date/verification
  consistency, honor the multi-company rule, expose the cancelled state and
  never disappear with a deleted site; the trend report tops the CAPA table at
  CAPA_REPORT_LIMIT with a note, charts over-threshold periods, and the
  station threshold is re-snapshotted when a detection moves to another
  station.
"""

import uuid
from datetime import date, timedelta

from lxml import etree
from psycopg2 import IntegrityError

from odoo import fields
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.tests import TransactionCase, tagged
from odoo.tools import mute_logger
from odoo.tools.safe_eval import safe_eval


@tagged("field_operation_pest_ipm", "post_install", "-at_install")
class TestPestIpm(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        suffix = uuid.uuid4().hex[:6]
        cls.company = cls.env.company
        cls.partner = cls.env["res.partner"].create({"name": f"IPM Customer {suffix}"})
        cls.other_partner = cls.env["res.partner"].create(
            {"name": f"IPM Other Customer {suffix}"}
        )
        cls.pest_type = cls.env["field.operation.pest.type"].create(
            {"name": f"IPM Roach {suffix}"}
        )
        cls.other_pest_type = cls.env["field.operation.pest.type"].create(
            {"name": f"IPM Fly {suffix}"}
        )
        cls.service_type = cls.env["field.operation.type"].create(
            {"name": f"IPM Pest Service {suffix}", "type": "pest"}
        )

    def _site(self, partner=None, name=None, **vals):
        values = {
            "name": name or f"IPM Site {uuid.uuid4().hex[:6]}",
            "partner_id": (partner or self.partner).id,
            "company_id": self.company.id,
        }
        values.update(vals)
        return self.env["field.operation.pest.site"].create(values)

    def _station(self, site=None, **vals):
        values = {
            "site_id": (site or self._site()).id,
            "station_type": "bait",
        }
        values.update(vals)
        return self.env["field.operation.pest.station"].create(values)

    def _detection(self, station=None, pest_type=None, **vals):
        values = {
            "station_id": (station or self._station()).id,
            "pest_type_id": (pest_type or self.pest_type).id,
            "detection_date": date(2026, 1, 10),
            "count": 1,
        }
        values.update(vals)
        return self.env["field.operation.pest.detection"].create(values)

    def _wizard(self, date_from, date_to, **vals):
        values = {"date_from": date_from, "date_to": date_to}
        values.update(vals)
        return self.env["field.operation.pest.ipm.wizard"].create(values)

    # ---------------------------------------------------------------- station
    def test_01_station_reference_and_qr_payload(self):
        station = self._station()
        self.assertTrue(station.name.startswith("IPM-"), station.name)
        self.assertEqual(station.qr_data, f"IPM-STATION:{station.name}")
        self.assertTrue(station.qr_code)

        custom = self._station(name="CUSTOM-1")
        self.assertEqual(custom.name, "CUSTOM-1")
        self.assertEqual(custom.qr_data, "IPM-STATION:CUSTOM-1")

    def test_02_station_relations_and_counts(self):
        site = self._site()
        station = self._station(site=site)
        self.assertEqual(station.partner_id, self.partner)
        self.assertEqual(station.company_id, self.company)
        self.assertEqual(station.detection_count, 0)

        detection = self._detection(station=station)
        self.assertEqual(station.detection_count, 1)
        action = station.action_view_detections()
        self.assertEqual(action["res_model"], "field.operation.pest.detection")
        self.assertIn(("station_id", "=", station.id), action["domain"])
        self.assertEqual(action["context"]["default_station_id"], station.id)
        self.assertEqual(detection.station_id, station)

    def test_03_station_position_must_stay_on_the_plan(self):
        with self.assertRaises(ValidationError):
            self._station(position_x=101.0)
        with self.assertRaises(ValidationError):
            self._station(position_y=-0.1)
        station = self._station(position_x=100.0, position_y=0.0)
        self.assertEqual(station.position_x, 100.0)
        self.assertEqual(station.position_y, 0.0)

    # -------------------------------------------------------------- threshold
    def test_04_threshold_is_snapshotted_on_detection(self):
        station = self._station(activity_threshold=2)
        at_limit = self._detection(station=station, count=2)
        over = self._detection(station=station, count=3)
        self.assertFalse(at_limit.is_over_threshold)
        self.assertTrue(over.is_over_threshold)
        self.assertEqual(over.activity_threshold, 2)

        station.write({"activity_threshold": 5})
        over.invalidate_recordset()
        self.assertTrue(over.is_over_threshold)
        self.assertEqual(over.activity_threshold, 2)

        later = self._detection(station=station, count=3)
        self.assertEqual(later.activity_threshold, 5)
        self.assertFalse(later.is_over_threshold)

        over.write({"count": 2})
        self.assertFalse(over.is_over_threshold)

    def test_05_detection_count_must_be_positive(self):
        station = self._station()
        with self.assertRaises(ValidationError):
            self._detection(station=station, count=0)
        with self.assertRaises(ValidationError):
            self._detection(station=station, count=-2)

    # -------------------------------------------------------------- detection
    def test_06_detection_summary_and_relations(self):
        site = self._site(partner=self.other_partner)
        station = self._station(site=site)
        detection = self._detection(
            station=station,
            pest_type=self.other_pest_type,
            detection_date=date(2026, 2, 3),
        )
        self.assertEqual(
            detection.name,
            f"{station.name} - {self.other_pest_type.name} - 2026-02-03",
        )
        self.assertEqual(detection.site_id, site)
        self.assertEqual(detection.partner_id, self.other_partner)
        self.assertEqual(detection.company_id, self.company)

    def test_07_detection_links_only_pest_services(self):
        operation = self.env["field.operation"].create(
            {
                "subject": "IPM Service",
                "partner_id": self.partner.id,
                "service_type_id": self.service_type.id,
            }
        )
        detection = self._detection(operation_id=operation.id)
        self.assertEqual(detection.operation_id, operation)

        other_type = self.env["field.operation.type"].create(
            {"name": f"IPM General Service {uuid.uuid4().hex[:6]}", "type": "general"}
        )
        non_pest_service = self.env["field.operation"].create(
            {
                "subject": "Non Pest Service",
                "partner_id": self.partner.id,
                "service_type_id": other_type.id,
            }
        )
        with self.assertRaises(ValidationError):
            self._detection(operation_id=non_pest_service.id)

    # ----------------------------------------------------------------- wizard
    def test_08_wizard_defaults_and_period_validation(self):
        today = fields.Date.context_today(self.env.user)
        wizard = self._wizard(today, today)
        self.assertEqual(wizard.date_to, fields.Date.context_today(wizard))
        self.assertEqual(len(wizard._period_keys()), 1)
        with self.assertRaises(ValidationError):
            self._wizard(date(2026, 11, 1), date(2026, 10, 1))

        wizard_model = self.env["field.operation.pest.ipm.wizard"]
        default_wizard = wizard_model.create({})
        self.assertEqual(
            default_wizard.date_to, fields.Date.context_today(default_wizard)
        )
        self.assertEqual(len(default_wizard._period_keys()), 12)

    def test_09_trend_data_zero_fills_quiet_periods(self):
        station = self._station(activity_threshold=2)
        site = station.site_id
        self._detection(
            station=station,
            pest_type=self.pest_type,
            detection_date=date(2026, 1, 10),
            count=1,
        )
        self._detection(
            station=station,
            pest_type=self.pest_type,
            detection_date=date(2026, 2, 10),
            count=3,
        )
        self._detection(
            station=station,
            pest_type=self.other_pest_type,
            detection_date=date(2026, 2, 11),
            count=1,
        )
        wizard = self._wizard(date(2026, 1, 1), date(2026, 4, 30))
        data = wizard._get_trend_data()
        self.assertEqual(
            [period["key"] for period in data["periods"]],
            ["2026-01", "2026-02", "2026-03", "2026-04"],
        )
        locations = data["locations"]
        self.assertEqual([row["kind"] for row in locations], ["customer", "site"])
        self.assertEqual(locations[0]["name"], self.partner.name)
        self.assertEqual(locations[1]["name"], site.name)
        self.assertEqual(
            locations[1]["counts"],
            {"2026-01": 1, "2026-02": 4, "2026-03": 0, "2026-04": 0},
        )
        self.assertEqual(locations[0]["total"], 5)
        self.assertEqual(locations[0]["detections"], 3)
        self.assertEqual(locations[0]["exceedances"], 1)
        self.assertEqual(locations[0]["stations"], 1)
        self.assertEqual(locations[1]["total"], 5)

        types = {row["name"]: row for row in data["types"]}
        self.assertEqual(types[self.pest_type.name]["total"], 4)
        self.assertEqual(types[self.pest_type.name]["detections"], 2)
        self.assertEqual(types[self.pest_type.name]["share"], 80.0)
        self.assertEqual(types[self.other_pest_type.name]["total"], 1)
        self.assertEqual(types[self.other_pest_type.name]["share"], 20.0)
        self.assertEqual(data["totals"]["count"], 5)
        self.assertEqual(data["totals"]["detections"], 3)
        self.assertEqual(data["totals"]["exceedances"], 1)
        self.assertEqual(data["totals"]["stations"], 1)
        self.assertEqual(data["totals"]["sites"], 1)
        self.assertEqual(data["totals"]["customers"], 1)
        self.assertEqual(len(data["exceedances"]), 1)
        self.assertEqual(data["exceedances"][0]["customer"], self.partner.name)
        self.assertEqual(data["exceedances"][0]["count"], 3)
        self.assertEqual(data["exceedances"][0]["threshold"], 2)
        self.assertEqual(wizard.detection_count, 3)
        self.assertEqual(wizard.exceedance_count, 1)

    def test_10_trend_filters_site_pest_type_and_quarter(self):
        site = self._site()
        other_site = self._site(partner=self.other_partner)
        station = self._station(site=site)
        other_station = self._station(site=other_site)
        self._detection(
            station=station,
            pest_type=self.pest_type,
            detection_date=date(2026, 2, 20),
            count=2,
        )
        self._detection(
            station=station,
            pest_type=self.other_pest_type,
            detection_date=date(2026, 5, 10),
            count=1,
        )
        self._detection(
            station=other_station,
            pest_type=self.pest_type,
            detection_date=date(2026, 5, 11),
            count=9,
        )
        wizard = self._wizard(
            date(2026, 2, 15),
            date(2026, 5, 15),
            group_by="quarter",
            site_ids=[(6, 0, site.ids)],
            pest_type_ids=[(6, 0, self.pest_type.ids)],
        )
        data = wizard._get_trend_data()
        self.assertEqual(
            [period["key"] for period in data["periods"]],
            ["2026-Q1", "2026-Q2"],
        )
        self.assertEqual(
            [period["label"] for period in data["periods"]],
            ["Q1 2026", "Q2 2026"],
        )
        self.assertEqual(data["totals"]["count"], 2)
        self.assertEqual(data["totals"]["detections"], 1)
        self.assertEqual(data["totals"]["customers"], 1)
        self.assertEqual(len(data["types"]), 1)
        self.assertEqual(data["types"][0]["name"], self.pest_type.name)
        self.assertEqual(
            [row["kind"] for row in data["locations"]], ["customer", "site"]
        )
        self.assertEqual(data["locations"][1]["name"], site.name)
        self.assertEqual(wizard.detection_count, 1)

    def test_11_trend_report_renders(self):
        station = self._station(activity_threshold=1)
        self._detection(
            station=station,
            pest_type=self.pest_type,
            detection_date=date(2026, 10, 10),
            count=2,
        )
        wizard = self._wizard(date(2026, 10, 1), date(2026, 10, 31))
        html, report_type = (
            self.env["ir.actions.report"]
            .with_context(lang="en_US")
            ._render_qweb_html(
                "field_operation_pest_ipm.pest_ipm_trend_report", wizard.ids
            )
        )
        self.assertEqual(report_type, "html")
        self.assertIn(b"Pest Control IPM Trend Report", html)
        self.assertIn(b"Customer / Location", html)
        self.assertIn(self.partner.name.encode(), html)
        self.assertIn(station.site_id.name.encode(), html)
        self.assertIn(self.pest_type.name.encode(), html)
        self.assertIn(station.name.encode(), html)

    # ------------------------------------------------------------------ views
    def test_12_actions_views_and_menus_are_wired(self):
        action = self.env.ref(
            "field_operation_pest_ipm.action_field_operation_pest_ipm_trend"
        )
        self.assertEqual(action.res_model, "field.operation.pest.detection")
        context = safe_eval(action.context)
        self.assertEqual(context["pivot_measures"], ["count", "__count__"])
        self.assertEqual(context["graph_measure"], "count")
        self.assertEqual(context["pivot_row_groupby"], ["partner_id", "site_id"])
        self.assertEqual(context["graph_groupbys"], ["partner_id", "site_id"])
        self.assertEqual(
            {view.view_mode for view in action.view_ids},
            {"list", "pivot", "graph"},
        )
        pivot = self.env.ref(
            "field_operation_pest_ipm.view_field_operation_pest_ipm_pivot"
        )
        pivot_arch = etree.fromstring(pivot.arch)
        self.assertGreaterEqual(int(pivot.priority), 30)
        measures = [
            node.get("name")
            for node in pivot_arch.iter("field")
            if node.get("type") == "measure"
        ]
        self.assertEqual(measures, ["count"])
        row_fields = [
            node.get("name")
            for node in pivot_arch.iter("field")
            if node.get("type") == "row"
        ]
        self.assertEqual(row_fields, ["partner_id", "site_id"])

        paperformat = self.env.ref(
            "field_operation_pest_ipm.paperformat_pest_ipm_trend"
        )
        self.assertEqual(paperformat.orientation, "Landscape")
        # The module-owned header/footer live in the top/bottom margins.
        self.assertEqual(
            (
                paperformat.margin_top,
                paperformat.margin_bottom,
                paperformat.margin_left,
                paperformat.margin_right,
                paperformat.header_spacing,
            ),
            (17, 9, 10, 5, 14),
        )

        exceeded = self.env.ref(
            "field_operation_pest_ipm.action_field_operation_pest_ipm_exceeded"
        )
        self.assertIn("is_over_threshold", exceeded.domain)
        menu = self.env.ref("field_operation_pest_ipm.menu_field_operation_pest_ipm")
        self.assertEqual(
            menu.parent_id,
            self.env.ref("field_operation.menu_field_operation_root"),
        )

    # ---------------------------------------------------------------- subtype
    def test_13_pest_subtype_hierarchy_and_rollup(self):
        suffix = uuid.uuid4().hex[:6]
        parent_type = self.env["field.operation.pest.type"].create(
            {"name": f"IPM Rodent {suffix}"}
        )
        child_type = self.env["field.operation.pest.type"].create(
            {"name": f"IPM Sewer Rat {suffix}", "parent_id": parent_type.id}
        )
        self.assertEqual(
            child_type.display_name, f"{parent_type.name} / {child_type.name}"
        )
        with self.assertRaises(ValidationError):
            self.env["field.operation.pest.type"].create(
                {"name": f"IPM Deep {suffix}", "parent_id": child_type.id}
            )
        with self.assertRaises(ValidationError):
            parent_type.write({"parent_id": parent_type.id})

        station = self._station(activity_threshold=1)
        self._detection(
            station=station,
            pest_type=child_type,
            detection_date=date(2026, 3, 5),
            count=4,
        )
        wizard = self._wizard(
            date(2026, 3, 1),
            date(2026, 3, 31),
            pest_type_ids=[(6, 0, parent_type.ids)],
        )
        data = wizard._get_trend_data()
        self.assertEqual(wizard.detection_count, 1)
        types = data["types"]
        self.assertEqual(
            [row["name"] for row in types], [parent_type.name, child_type.name]
        )
        self.assertEqual([row["level"] for row in types], [0, 1])
        self.assertEqual(types[0]["total"], 4)
        self.assertEqual(types[0]["detections"], 1)
        self.assertEqual(types[0]["share"], 100.0)
        self.assertEqual(types[1]["total"], 4)
        self.assertEqual(types[1]["share"], 100.0)

    def test_14_customer_filter_and_customer_rows(self):
        site = self._site(partner=self.partner)
        other_site = self._site(partner=self.other_partner)
        station = self._station(site=site, activity_threshold=0)
        other_station = self._station(site=other_site, activity_threshold=0)
        self._detection(station=station, detection_date=date(2026, 4, 2), count=2)
        self._detection(station=other_station, detection_date=date(2026, 4, 3), count=7)
        wizard = self._wizard(
            date(2026, 4, 1),
            date(2026, 4, 30),
            partner_ids=[(6, 0, self.other_partner.ids)],
        )
        data = wizard._get_trend_data()
        self.assertEqual(wizard.detection_count, 1)
        self.assertEqual(data["totals"]["customers"], 1)
        self.assertEqual(data["totals"]["count"], 7)
        self.assertEqual(
            [row["name"] for row in data["locations"]],
            [self.other_partner.name, other_site.name],
        )
        self.assertEqual(data["exceedances"][0]["customer"], self.other_partner.name)
        self.assertEqual(data["scope"]["customers"], self.other_partner.name)

    # ------------------------------------------------------ security / delete
    def test_15_worker_has_no_ipm_access(self):
        worker_group = self.env.ref("field_operation.service_group_worker")
        worker = self.env["res.users"].create(
            {
                "name": "IPM Worker",
                "login": f"ipm_worker_{uuid.uuid4().hex[:8]}",
                "group_ids": [(6, 0, worker_group.ids)],
            }
        )
        for model in (
            "field.operation.pest.site",
            "field.operation.pest.station",
            "field.operation.pest.detection",
            "field.operation.pest.capa",
        ):
            with self.assertRaises(AccessError):
                self.env[model].with_user(worker).search_count([])

    def test_16_site_with_stations_cannot_be_deleted(self):
        site = self._site()
        station = self._station(site=site)
        capa = self._capa(site=site)
        with self.assertRaises(UserError):
            site.unlink()
        self.assertTrue(station.exists())
        station.unlink()
        # CAPA history is audit evidence: it blocks the delete as well.
        with self.assertRaises(UserError):
            site.unlink()
        self.assertTrue(capa.exists())
        capa.unlink()
        site.unlink()

    def test_17_station_reference_and_site_name_uniqueness(self):
        station = self._station(name=f"DUP-{uuid.uuid4().hex[:6]}")
        with mute_logger("odoo.sql_db"), self.assertRaises(IntegrityError):
            self._station(name=station.name)

        site_name = f"IPM Reuse Site {uuid.uuid4().hex[:6]}"
        site = self._site(name=site_name)
        with mute_logger("odoo.sql_db"), self.assertRaises(IntegrityError):
            self._site(name=site_name)
        site.write({"active": False})
        self.env.flush_all()
        reused = self._site(name=site_name)
        self.assertTrue(reused.active)
        self.assertNotEqual(reused, site)

    def test_18_report_notes_the_truncated_exceedance_table(self):
        station = self._station(activity_threshold=0)
        for day in range(1, 13):
            self._detection(
                station=station,
                detection_date=date(2026, 6, day),
                count=1,
            )
        wizard = self._wizard(date(2026, 6, 1), date(2026, 6, 30))
        data = wizard._get_trend_data()
        self.assertEqual(data["totals"]["exceedances"], 12)
        self.assertEqual(len(data["exceedances"]), 10)
        html, _report_type = (
            self.env["ir.actions.report"]
            .with_context(lang="en_US")
            ._render_qweb_html(
                "field_operation_pest_ipm.pest_ipm_trend_report", wizard.ids
            )
        )
        self.assertIn(b"Showing the latest", html)

    def test_19_period_columns_are_capped(self):
        # 12 monthly columns fit the landscape table, a 13th does not.
        self._wizard(date(2026, 1, 1), date(2026, 12, 31))
        with self.assertRaises(ValidationError):
            self._wizard(date(2026, 1, 1), date(2027, 1, 31))
        # Coarser groupings still take a long range (7 yearly columns).
        self._wizard(date(2020, 1, 1), date(2026, 12, 31), group_by="year")

    def test_20_report_formats_follow_the_language(self):
        station = self._station(activity_threshold=0)
        self._detection(
            station=station, detection_date=date(2026, 10, 5), count=2
        )
        wizard = self._wizard(date(2026, 10, 1), date(2026, 10, 31))
        data = wizard._get_trend_data()
        self.assertEqual(data["periods"][0]["label"], "Oct")
        self.assertNotEqual(data["exceedances"][0]["date"], "2026-10-05")
        self.assertEqual(data["types"][0]["share_text"], "100.0")
        self.assertEqual(data["printed_by"], wizard.create_uid.name)

        report = self.env["ir.actions.report"]._get_report(
            "field_operation_pest_ipm.pest_ipm_trend_report"
        )
        html, _report_type = (
            self.env["ir.actions.report"]
            .with_context(lang="en_US")
            ._render_qweb_html(
                "field_operation_pest_ipm.pest_ipm_trend_report", wizard.ids
            )
        )
        self.assertIn(b">Oct</span>", html)
        self.assertNotIn(b"2026-10-05", html)

        # The PDF pipeline needs one body plus separate header/footer docs.
        prepared = report._prepare_html(html, report_model=report.model)
        bodies, res_ids, header, footer, _args = prepared
        self.assertEqual(len(bodies), 1)
        self.assertEqual(res_ids, wizard.ids)
        self.assertTrue(header)
        self.assertTrue(footer)

    # ------------------------------------------------------------ CAPA actions
    def test_21_capa_reference_defaults_and_links(self):
        site = self._site()
        station = self._station(site=site, activity_threshold=1)
        detection = self._detection(station=station, count=2)
        capa = self._capa(
            site=site, station_id=station.id, detection_id=detection.id
        )
        self.assertTrue(capa.name.startswith("CAPA-"), capa.name)
        self.assertEqual(capa.partner_id, self.partner)
        self.assertEqual(capa.company_id, self.company)
        self.assertEqual(capa.responsible_id, self.env.user)
        self.assertEqual(capa.state, "open")
        self.assertEqual(capa.effectiveness, "pending")
        self.assertFalse(capa.is_overdue)
        self.assertEqual(site.capa_count, 1)
        action = site.action_view_capas()
        self.assertEqual(action["res_model"], "field.operation.pest.capa")
        self.assertIn(("site_id", "=", site.id), action["domain"])
        self.assertEqual(action["context"]["default_site_id"], site.id)

        other_site = self._site()
        other_station = self._station(site=other_site)
        other_detection = self._detection(station=other_station)
        with self.assertRaises(ValidationError):
            self._capa(site=site, station_id=other_station.id)
        with self.assertRaises(ValidationError):
            self._capa(site=site, detection_id=other_detection.id)

    def test_22_capa_dates_overdue_and_effectiveness(self):
        today = fields.Date.context_today(self.env.user)
        cancelled = self._capa(
            date_open=today - timedelta(days=10),
            date_deadline=today - timedelta(days=1),
        )
        self.assertTrue(cancelled.is_overdue)
        cancelled.write({"state": "cancelled"})
        self.assertFalse(cancelled.is_overdue)

        overdue = self._capa(
            date_open=today - timedelta(days=10),
            date_deadline=today - timedelta(days=1),
        )
        self.assertTrue(overdue.is_overdue)

        with self.assertRaises(ValidationError):
            self._capa(date_open=today, date_deadline=today - timedelta(days=1))
        with self.assertRaises(ValidationError):
            self._capa(date_open=today, date_closed=today - timedelta(days=1))
        with self.assertRaises(ValidationError):
            self._capa(date_open=today, verification_date=today)
        with self.assertRaises(ValidationError):
            self._capa(state="verified")
        with self.assertRaises(ValidationError):
            self._capa(date_open=today, state="done")
        with self.assertRaises(ValidationError):
            self._capa(date_open=today, date_closed=today)

        verified = self._capa(
            date_open=today,
            date_closed=today,
            state="verified",
            effectiveness="effective",
            verified_by=self.env.user.id,
            verification_date=today,
            verification_note="No new activity for three months",
        )
        self.assertEqual(verified.effectiveness, "effective")
        self.assertTrue(verified.verified_by)
        with self.assertRaises(ValidationError):
            verified.write({"effectiveness": "pending"})
        with self.assertRaises(ValidationError):
            verified.write({"verification_date": today - timedelta(days=5)})

        # is_overdue understands =, !=, in and not in domains.
        Capa = self.env["field.operation.pest.capa"]
        self.assertIn(overdue, Capa.search([("is_overdue", "=", True)]))
        self.assertNotIn(verified, Capa.search([("is_overdue", "=", True)]))
        self.assertIn(
            overdue, Capa.search([("is_overdue", "in", [True, False])])
        )
        self.assertEqual(
            Capa.search([("is_overdue", "not in", [True, False])]), Capa
        )
        self.assertNotIn(overdue, Capa.search([("is_overdue", "!=", True)]))

    def test_23_capa_security_and_menus(self):
        worker_group = self.env.ref("field_operation.service_group_worker")
        worker = self.env["res.users"].create(
            {
                "name": "IPM CAPA Worker",
                "login": f"ipm_capa_worker_{uuid.uuid4().hex[:8]}",
                "group_ids": [(6, 0, worker_group.ids)],
            }
        )
        with self.assertRaises(AccessError):
            self.env["field.operation.pest.capa"].with_user(worker).search_count(
                []
            )

        action = self.env.ref(
            "field_operation_pest_ipm.action_field_operation_pest_ipm_capas"
        )
        self.assertEqual(action.res_model, "field.operation.pest.capa")
        menu = self.env.ref(
            "field_operation_pest_ipm.menu_field_operation_pest_ipm_capas"
        )
        self.assertEqual(menu.action, action)
        self.assertEqual(
            menu.parent_id,
            self.env.ref("field_operation_pest_ipm.menu_field_operation_pest_ipm"),
        )
        form = self.env.ref(
            "field_operation_pest_ipm.view_field_operation_pest_capa_form"
        )
        self.assertTrue(form)
        # The statusbar filters to visibleSelection (core statusbar_field.js):
        # a state missing from this list is unreachable from the form.
        self.assertIn("cancelled", form.arch_db)
        self.assertIn(
            'statusbar_visible="open,in_progress,done,verified,cancelled"',
            form.arch_db,
        )

    def test_24_report_trend_chart_catch_and_problem_areas(self):
        site_a = self._site()
        site_b = self._site(partner=self.other_partner)
        bait = self._station(
            site=site_a, station_type="bait", activity_threshold=1
        )
        glue = self._station(
            site=site_a, station_type="glue", activity_threshold=0
        )
        light = self._station(
            site=site_b, station_type="light", activity_threshold=2
        )
        self._detection(
            station=bait,
            detection_date=date(2026, 2, 10),
            count=3,
            severity="high",
        )
        self._detection(
            station=glue,
            detection_date=date(2026, 2, 11),
            count=2,
            severity="low",
        )
        self._detection(
            station=light,
            detection_date=date(2026, 3, 5),
            count=1,
            severity="medium",
        )
        wizard = self._wizard(date(2026, 2, 1), date(2026, 3, 31))
        data = wizard._get_trend_data()

        chart = data["chart"]
        self.assertEqual([bar["count"] for bar in chart], [5, 1])
        self.assertEqual(chart[0]["height"], 62)
        self.assertGreater(chart[0]["height"], chart[1]["height"])
        self.assertEqual(chart[0]["offset"], 0)
        self.assertTrue(chart[0]["over"])
        self.assertFalse(chart[1]["over"])
        self.assertEqual(data["chart_max"], 5)

        catch = {row["type"]: row for row in data["catch"]["rows"]}
        self.assertEqual(
            set(catch), {"Bait Station", "Glue Board", "Light Trap"}
        )
        self.assertEqual(catch["Bait Station"]["count"], 3)
        self.assertEqual(catch["Glue Board"]["average_text"], "2.0")
        self.assertEqual(data["catch"]["totals"]["count"], 6)
        self.assertEqual(data["catch"]["totals"]["stations"], 3)
        self.assertEqual(data["catch"]["totals"]["share_text"], "100.0")

        areas = data["problem_areas"]
        self.assertEqual([row["site"] for row in areas], [site_a.name])
        self.assertEqual(areas[0]["severity"], "high")
        self.assertEqual(areas[0]["severity_label"], "High")
        self.assertEqual(areas[0]["stations"], 2)
        self.assertEqual(areas[0]["exceedances"], 2)
        self.assertEqual(areas[0]["worst_text"], "3 / 1")
        self.assertEqual(areas[0]["total"], 5)

        html, _report_type = (
            self.env["ir.actions.report"]
            .with_context(lang="en_US")
            ._render_qweb_html(
                "field_operation_pest_ipm.pest_ipm_trend_report", wizard.ids
            )
        )
        for needle in (
            b"Activity Trend (Pest Count per Period)",
            b"Catch Analysis by Station Type",
            b"Problem Areas",
            b"Bait Station",
            b"Glue Board",
            b"3 / 1",
        ):
            self.assertIn(needle, html)

    def test_25_report_capa_section_and_scope_filters(self):
        site_a = self._site()
        site_b = self._site(partner=self.other_partner)
        capa_ok = self._capa(
            site=site_a,
            date_open=date(2026, 4, 2),
            date_deadline=date(2026, 4, 20),
            date_closed=date(2026, 4, 15),
            state="verified",
            effectiveness="effective",
            verified_by=self.env.user.id,
            verification_date=date(2026, 4, 20),
            verification_note="Follow-up visit clean",
        )
        capa_open = self._capa(
            site=site_b,
            date_open=date(2026, 4, 10),
            action_type="preventive",
            problem="Standing water near the drain",
            action_plan="Repair the drainage slope",
        )
        capa_later = self._capa(site=site_a, date_open=date(2026, 6, 1))
        wizard = self._wizard(date(2026, 4, 1), date(2026, 4, 30))
        data = wizard._get_trend_data()
        names = {row["name"] for row in data["capas"]}
        self.assertEqual(names, {capa_ok.name, capa_open.name})
        self.assertNotIn(capa_later.name, names)

        summary = data["capa_summary"]
        self.assertEqual(data["capa_note"], "")
        self.assertEqual(summary["total"], 2)
        self.assertEqual(summary["verified"], 1)
        self.assertEqual(summary["open"], 1)
        self.assertEqual(summary["effective"], 1)
        self.assertEqual(summary["pending"], 1)
        self.assertEqual(summary["overdue"], 0)
        ok_row = next(
            row for row in data["capas"] if row["name"] == capa_ok.name
        )
        self.assertEqual(ok_row["effectiveness"], "Effective")
        self.assertIn(self.env.user.name, ok_row["verification"])

        filtered = self._wizard(
            date(2026, 4, 1),
            date(2026, 4, 30),
            partner_ids=[(6, 0, self.other_partner.ids)],
        )
        self.assertEqual(
            [row["name"] for row in filtered._get_trend_data()["capas"]],
            [capa_open.name],
        )

        html, _report_type = (
            self.env["ir.actions.report"]
            .with_context(lang="en_US")
            ._render_qweb_html(
                "field_operation_pest_ipm.pest_ipm_trend_report", wizard.ids
            )
        )
        for needle in (
            b"Corrective and Preventive Actions (CAPA)",
            capa_ok.name.encode(),
            b"Verified",
            b"Effective",
            b"Follow-up visit clean",
        ):
            self.assertIn(needle, html)

    def _capa(self, site=None, **vals):
        values = {
            "site_id": (site or self._site()).id,
            "problem": "Rodent activity behind the loading dock",
            "action_plan": "Seal the gap and add two bait stations",
        }
        values.update(vals)
        return self.env["field.operation.pest.capa"].create(values)

    def test_26_detection_station_move_refreshes_threshold(self):
        station_a = self._station(activity_threshold=1)
        station_b = self._station(
            site=station_a.site_id, activity_threshold=5
        )
        detection = self._detection(station=station_a, count=2)
        self.assertEqual(detection.activity_threshold, 1)
        self.assertTrue(detection.is_over_threshold)

        # Rewriting the same station keeps the historical snapshot.
        station_a.write({"activity_threshold": 9})
        detection.write({"station_id": station_a.id})
        self.assertEqual(detection.activity_threshold, 1)
        self.assertTrue(detection.is_over_threshold)

        # Moving to another station snapshots that station's threshold.
        detection.write({"station_id": station_b.id, "count": 3})
        self.assertEqual(detection.activity_threshold, 5)
        self.assertFalse(detection.is_over_threshold)

        # An explicit threshold in the payload is respected.
        detection.write({"station_id": station_a.id, "activity_threshold": 4})
        self.assertEqual(detection.activity_threshold, 4)
        self.assertFalse(detection.is_over_threshold)

    def test_27_capa_report_table_is_capped_with_note(self):
        site = self._site()
        for index in range(32):
            self._capa(
                site=site,
                date_open=date(2026, 5, 2),
                problem=f"CAPA problem {index}",
                action_plan=f"CAPA action {index}",
            )
        wizard = self._wizard(date(2026, 5, 1), date(2026, 5, 31))
        data = wizard._get_trend_data()
        self.assertEqual(data["capa_summary"]["total"], 32)
        self.assertEqual(len(data["capas"]), 30)
        self.assertIn("Showing the latest 30 of 32", data["capa_note"])
        html, _report_type = (
            self.env["ir.actions.report"]
            .with_context(lang="en_US")
            ._render_qweb_html(
                "field_operation_pest_ipm.pest_ipm_trend_report", wizard.ids
            )
        )
        self.assertIn(b"Showing the latest 30 of 32", html)

    def test_28_capa_multi_company_rule(self):
        company_b = self.env["res.company"].create(
            {"name": f"IPM Company B {uuid.uuid4().hex[:6]}"}
        )
        user = self.env["res.users"].create(
            {
                "name": "IPM CAPA Multi Co",
                "login": f"ipm_capa_multi_{uuid.uuid4().hex[:8]}",
                "company_id": self.company.id,
                "company_ids": [(6, 0, [self.company.id])],
                "group_ids": [
                    (
                        6,
                        0,
                        [
                            self.env.ref("base.group_user").id,
                            self.env.ref(
                                "field_operation.service_group_user"
                            ).id,
                        ],
                    )
                ],
            }
        )
        capa_a = self._capa(site=self._site())
        capa_b = self._capa(site=self._site(company_id=company_b.id))
        Capa = self.env["field.operation.pest.capa"].with_user(user)
        visible = Capa.search([])
        self.assertIn(capa_a, visible)
        self.assertNotIn(capa_b, visible)
        with self.assertRaises(AccessError):
            capa_b.with_user(user).read(["name"])
