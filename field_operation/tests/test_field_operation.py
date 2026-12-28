"""Regression tests for the field_operation core module.

Each test targets a concrete bug that was found during the v19 review:
* team kanban crashed because ``_read_group`` does not return an implicit
  ``__count`` aggregate anymore (v18/v19) and ``draft`` was missing from the
  status counters;
* the stored partner service counter was never invalidated when an operation
  was added to a child contact;
* the portal PDF download used a non existing report xml:id;
* the "This Week" / "Last Week" search filters were off by one week;
* ``date_localization`` was overwritten by a compute method;
* the team dashboard issued one query per team per period (N+1);
* the team kanban graph data used the pre-17 ``{'label', 'value'}`` shape,
  which the current ``dashboard_graph`` widget cannot read: it reads
  ``data[0].values`` and threw ``Cannot read properties of undefined`` on every
  team having a service today;
"""

import json
from datetime import date, timedelta

from dateutil.relativedelta import relativedelta
from lxml import etree

from odoo import fields
from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase, tagged
from odoo.tools.safe_eval import safe_eval


@tagged("field_operation", "post_install", "-at_install")
class TestFieldOperation(TransactionCase):
    def test_01_team_kanban_counts_all_statuses(self):
        """Team dashboard must not raise and must count every status, draft too."""
        team = self.env["field.operation.team"].create({"name": "Test Team"})
        self.env["field.operation"].create(
            {
                "subject": "Today Service",
                "start_date": fields.Datetime.now(),
                "team_id": team.id,
                "status": "draft",
            }
        )

        data = team._get_kanban_data()

        self.assertEqual(data["today"]["counts"]["draft"], 1)
        self.assertEqual(data["today"]["total"], 1)
        self.assertTrue(data["has_entries"])

    def test_02_partner_count_follows_child_contacts(self):
        """The parent company's stored counter must follow child contacts."""
        company = self.env["res.partner"].create(
            {
                "name": "Counter Test Company",
                "is_company": True,
            }
        )
        contact = self.env["res.partner"].create(
            {
                "name": "Counter Test Contact",
                "parent_id": company.id,
            }
        )

        operation = self.env["field.operation"].create(
            {
                "subject": "Child Service",
                "partner_id": contact.id,
            }
        )

        self.assertEqual(contact.field_operation_count, 1)
        self.assertEqual(company.field_operation_count, 1)

        operation.unlink()
        self.assertEqual(company.field_operation_count, 0)

    def test_03_partner_action_domain_matches_counter(self):
        """The smart button list and the counter must use the same domain."""
        company = self.env["res.partner"].create(
            {
                "name": "Domain Test Company",
                "is_company": True,
            }
        )
        action = company.action_view_field_operation()
        self.assertEqual(action["domain"], [("partner_id", "child_of", company.id)])

    def test_04_portal_pdf_report_exists(self):
        """The report xml:id used by the portal download route must exist."""
        report = self.env.ref("field_operation.field_operation_action_pdf")
        self.assertEqual(report.model, "field.operation")
        self.assertFalse(
            self.env.ref(
                "field_operation.action_report_field_operation",
                raise_if_not_found=False,
            )
        )

    def test_05_week_filters_cover_the_current_week(self):
        """'This Week'/'Last Week' filters must use the real Monday of the week."""
        arch = etree.fromstring(
            self.env.ref("field_operation.view_field_operation_filter").arch
        )
        domains = {
            node.get("name"): node.get("domain")
            for node in arch.iter("filter")
            if node.get("name") in ("this_week", "last_week")
        }
        self.assertIn("this_week", domains)
        self.assertIn("last_week", domains)

        cases = [
            (date(2026, 9, 21), date(2026, 9, 21)),  # Monday
            (date(2026, 9, 23), date(2026, 9, 21)),  # Wednesday
            (date(2026, 9, 20), date(2026, 9, 14)),  # Sunday
        ]
        for today, expected_start in cases:
            context = {
                "context_today": lambda today=today: today,
                "relativedelta": relativedelta,
            }
            this_week = safe_eval(domains["this_week"], context)
            last_week = safe_eval(domains["last_week"], context)
            self.assertEqual(
                this_week[0][2], expected_start, f"this_week start for {today}"
            )
            self.assertEqual(
                this_week[1][2],
                expected_start + timedelta(days=7),
                f"this_week end for {today}",
            )
            self.assertEqual(
                last_week[0][2],
                expected_start - timedelta(days=7),
                f"last_week start for {today}",
            )
            self.assertEqual(
                last_week[1][2], expected_start, f"last_week end for {today}"
            )

    def test_06_date_localization_is_not_computed(self):
        """``date_localization`` must only be set by the geolocation flows."""
        company = self.env["res.partner"].create(
            {
                "name": "Geo Test Company",
                "is_company": True,
                "partner_latitude": 41.0,
                "partner_longitude": 29.0,
            }
        )
        operation = self.env["field.operation"].create(
            {
                "subject": "Geo Service",
                "partner_id": company.id,
            }
        )
        fixed_date = fields.Datetime.now() - timedelta(days=1)
        operation.write({"date_localization": fixed_date})

        company.write({"partner_latitude": 42.0})

        self.assertEqual(operation.date_localization, fixed_date)

    def test_07_team_service_count(self):
        """The service counter of a team must follow its operations."""
        team = self.env["field.operation.team"].create({"name": "Counter Team"})
        self.assertEqual(team.service_count, 0)
        self.env["field.operation"].create(
            {
                "subject": "Team Service",
                "team_id": team.id,
            }
        )
        self.assertEqual(team.service_count, 1)

    def test_08_team_kanban_data_is_batched(self):
        """Batch kanban data must serve several teams with correct counters."""
        team_a = self.env["field.operation.team"].create({"name": "Batch A"})
        team_b = self.env["field.operation.team"].create({"name": "Batch B"})
        self.env["field.operation"].create(
            {
                "subject": "Planned Today",
                "team_id": team_a.id,
                "start_date": fields.Datetime.now(),
                "status": "planned",
            }
        )

        data = (team_a + team_b)._get_kanban_data_batch()

        self.assertEqual(data[team_a.id]["today"]["counts"]["planned"], 1)
        self.assertEqual(data[team_a.id]["today"]["total"], 1)
        self.assertTrue(data[team_a.id]["has_entries"])
        self.assertEqual(data[team_b.id]["today"]["total"], 0)
        self.assertFalse(data[team_b.id]["has_entries"])
        # Per-team public API and computes stay consistent with the batch
        self.assertEqual(team_a._get_kanban_data()["today"]["total"], 1)
        self.assertEqual(team_a.service_count, 1)
        self.assertEqual(team_b.service_count, 0)

        # The graph must be the shape the dashboard_graph widget reads
        # (`data[0].values`). The old `[{'label': 'Week 1', 'value': 3}]` list
        # made the kanban throw "Cannot read properties of undefined (reading
        # 'map')" on every team having a service today.
        graph = (team_a + team_b)._get_graph_data_batch()
        series = graph[team_a.id]
        self.assertEqual(len(series), 1, "one series, not a bare list of points")
        self.assertEqual(set(series[0]), {"key", "values", "is_sample_data"})
        self.assertEqual(len(series[0]["values"]), 4)
        for point in series[0]["values"]:
            self.assertTrue(set(point) >= {"x", "y"}, point)
            self.assertIsInstance(point["y"], int)
        # The service created above is today's, so it lands in the last bucket.
        self.assertEqual(series[0]["values"][-1]["y"], 1)
        self.assertFalse(series[0]["is_sample_data"])
        # A team with nothing to show still gets four zeroed points: the widget
        # reads values[0] whatever the data is.
        self.assertEqual(
            [point["y"] for point in graph[team_b.id][0]["values"]], [0, 0, 0, 0]
        )
        # And the value the kanban really receives parses back into that series.
        self.assertEqual(
            json.loads(team_a.kanban_graph)[0]["values"], series[0]["values"]
        )

    def test_09_partner_statistics_expose_service_counter(self):
        """The "Stats" cell of a contact must expose the service counter badge."""
        company = self.env["res.partner"].create(
            {"name": "Stats Company", "is_company": True}
        )
        contact = self.env["res.partner"].create(
            {
                "name": "Stats Contact",
                "parent_id": company.id,
            }
        )
        # No service yet -> hook must not add any entry to the JSON cell.
        # An empty fields.Json value reads back as False, not []:
        # Json.convert_to_cache turns a falsy value into None and
        # convert_to_record maps None to False (odoo/orm/fields_misc.py:67-74).
        self.assertFalse(company.application_statistics)

        self.env["field.operation"].create(
            {
                "subject": "Stats Service",
                "partner_id": contact.id,
            }
        )
        company.invalidate_recordset()

        stats = company.application_statistics
        self.assertEqual(len(stats), 1)
        self.assertEqual(stats[0]["iconClass"], "fa-tasks")
        self.assertEqual(stats[0]["label"], self.env._("Services"))
        # Counter is recursive (child contacts included), badge must match it
        self.assertEqual(stats[0]["value"], company.field_operation_count)

    def test_10_contact_mobile_reads_through_without_writing_back(self):
        """The contact phone stays the master record: the job copy only follows it.

        ``contact_mobile`` was a writable related field: editing the phone on a
        job silently rewrote ``res.partner.phone`` for every document of that
        contact (measured: 222 -> 999), including through list ``multi_edit``.
        It is readonly now — a revert to ``readonly=False`` must fail this test.
        """
        partner = self.env["res.partner"].create(
            {"name": "Phone Owner", "phone": "111222333"}
        )
        contact = self.env["res.partner"].create(
            {"name": "Phone Contact", "parent_id": partner.id, "phone": "999888777"}
        )
        operation = self.env["field.operation"].create(
            {"subject": "Phone Job", "partner_id": partner.id, "contact_id": contact.id}
        )
        self.assertEqual(operation.contact_mobile, "999888777")
        self.assertTrue(
            self.env["field.operation"]._fields["contact_mobile"].readonly,
            "a writable related field would overwrite res.partner.phone",
        )

        operation.write({"contact_mobile": "000000000"})
        self.assertEqual(
            contact.phone,
            "999888777",
            "the write must not travel back to the contact's phone",
        )

        contact.phone = "444555666"
        operation.invalidate_recordset(["contact_mobile"])
        self.assertEqual(operation.contact_mobile, "444555666")

    def test_11_double_booking_a_person_is_refused(self):
        """The overlap half of ``_check_team_integrity`` stays in the core.

        The leave half moved to ``field_operation_holiday`` (with its own test),
        so this pins that a real double booking is still refused here, without
        any time off module installed.
        """
        employee = self.env["hr.employee"].create({"name": "Overlap Test Employee"})
        vals = {
            "subject": "First Job",
            "person_ids": [(6, 0, employee.ids)],
            "start_date": "2026-03-10 08:00:00",
            "end_date": "2026-03-10 10:00:00",
            "status": "planned",
        }
        # The error message is translated: pin the language so the test does
        # not depend on the language of the database it runs on.
        operation_model = self.env["field.operation"].with_context(lang="en_US")
        operation_model.create(vals)

        with self.assertRaises(ValidationError) as error:
            operation_model.create(
                dict(
                    vals,
                    subject="Second Job",
                    start_date="2026-03-10 09:00:00",
                    end_date="2026-03-10 11:00:00",
                )
            )

        message = str(error.exception)
        self.assertIn("Overlap Test Employee", message)
        self.assertIn("already assigned to job", message)

    def test_12_default_analysis_measures_avoid_the_money_field(self):
        """The default measures must not ask for a group restricted field.

        The web client reads the measure from the action context, not from the
        group restricted arch, so a service_price context measure reappears for
        viewers the arch hides it from.
        """
        action = self.env.ref("field_operation.action_field_operation")
        context = safe_eval(action.context or "{}")
        self.assertEqual(context["graph_measure"], "total_work")
        self.assertEqual(context["pivot_measures"], ["total_work"])

    def test_13_batch_write_refuses_internal_double_booking(self):
        """A single write() over two overlapping records must raise (issue #66).

        The competitor lookup excludes the whole batch to avoid self-matches,
        so the pairs inside that batch need their own check. Writing the same
        two records one by one already raised before this fix.
        """
        employee = self.env["hr.employee"].create({"name": "Batch Write Employee"})
        base = {
            "person_ids": [(6, 0, employee.ids)],
            "status": "draft",
        }
        operation_model = self.env["field.operation"].with_context(lang="en_US")
        first = operation_model.create(
            dict(
                base,
                subject="Batch Write First",
                start_date="2026-04-10 08:00:00",
                end_date="2026-04-10 10:00:00",
            )
        )
        second = operation_model.create(
            dict(
                base,
                subject="Batch Write Second",
                start_date="2026-04-10 09:00:00",
                end_date="2026-04-10 11:00:00",
            )
        )

        with self.assertRaises(ValidationError) as error:
            (first + second).write({"status": "planned"})

        message = str(error.exception)
        self.assertIn("Batch Write Employee", message)
        self.assertIn("already assigned to job", message)

    def test_14_batch_create_refuses_internal_double_booking(self):
        """The same batch hole exists on create(); close it too."""
        employee = self.env["hr.employee"].create({"name": "Batch Create Employee"})
        person = [(6, 0, employee.ids)]
        operation_model = self.env["field.operation"].with_context(lang="en_US")

        with self.assertRaises(ValidationError) as error:
            operation_model.create(
                [
                    {
                        "subject": "Batch Create First",
                        "person_ids": person,
                        "start_date": "2026-05-10 08:00:00",
                        "end_date": "2026-05-10 10:00:00",
                        "status": "planned",
                    },
                    {
                        "subject": "Batch Create Second",
                        "person_ids": person,
                        "start_date": "2026-05-10 09:00:00",
                        "end_date": "2026-05-10 11:00:00",
                        "status": "planned",
                    },
                ]
            )

        message = str(error.exception)
        self.assertIn("Batch Create Employee", message)
        self.assertIn("already assigned to job", message)

    def test_15_contact_computed_from_company_children(self):
        """A company customer keeps its child contact instead of an empty one.

        ``address_get(["contact"])`` answered the customer company itself (a
        company's ``type`` is ``contact``) and the compute then dropped it for
        being a company: 10+ delivery addresses and two contact children still
        left ``contact_id`` empty.
        """
        company = self.env["res.partner"].create(
            {"name": "Contact Compute Company", "is_company": True}
        )
        address = self.env["res.partner"].create(
            {"name": "Depo 1", "parent_id": company.id, "type": "delivery"}
        )
        first = self.env["res.partner"].create(
            {"name": "Ahmet Bey", "parent_id": company.id, "type": "contact"}
        )
        self.env["res.partner"].create(
            {"name": "Mehmet Bey", "parent_id": company.id, "type": "contact"}
        )
        operation = self.env["field.operation"].create(
            {
                "subject": "Company Contact",
                "partner_id": company.id,
                "address_id": address.id,
            }
        )
        self.assertEqual(operation.contact_id, first)

    def test_16_contact_under_delivery_address_is_found(self):
        """A contact nested under a delivery address is found at any depth."""
        company = self.env["res.partner"].create(
            {"name": "Nested Contact Company", "is_company": True}
        )
        address = self.env["res.partner"].create(
            {"name": "Depo 2", "parent_id": company.id, "type": "delivery"}
        )
        sub_address = self.env["res.partner"].create(
            {"name": "Depo 2B", "parent_id": address.id, "type": "delivery"}
        )
        nested = self.env["res.partner"].create(
            {"name": "Veli Bey", "parent_id": sub_address.id, "type": "contact"}
        )
        operation = self.env["field.operation"].create(
            {
                "subject": "Nested Contact",
                "partner_id": company.id,
                "address_id": address.id,
            }
        )
        self.assertEqual(operation.contact_id, nested)

    def _contact_domain(self, partner):
        """The ``contact_id`` domain of the form view evaluated for a partner."""
        view = self.env["field.operation"].get_view(view_type="form")
        arch = etree.fromstring(view["arch"])
        raw = arch.xpath("//field[@name='contact_id']")[0].get("domain")
        operation = self.env["field.operation"].new(
            {"partner_id": partner.id if partner else False}
        )
        operation._compute_partner_root_id()
        return safe_eval(
            raw,
            {
                "partner_id": operation.partner_id.id,
                "partner_root_id": operation.partner_root_id.id,
            },
        )

    def test_17_contact_domain_offers_what_the_compute_picks(self):
        """The selector offers the contacts the compute may pick, and no more.

        A company customer gets its contact children (direct or nested), not
        the company nor its delivery addresses; a person customer gets itself
        as a choice; with no customer the list is empty.
        """
        Partner = self.env["res.partner"]
        company = Partner.create({"name": "Domain Contact Company", "is_company": True})
        address = Partner.create(
            {"name": "Depo 3", "parent_id": company.id, "type": "delivery"}
        )
        direct = Partner.create(
            {"name": "Ali Bey", "parent_id": company.id, "type": "contact"}
        )
        nested = Partner.create(
            {"name": "Zeynep Hanim", "parent_id": address.id, "type": "contact"}
        )

        offered = Partner.search(self._contact_domain(company))
        self.assertIn(direct, offered)
        self.assertIn(nested, offered)
        self.assertNotIn(company, offered)
        self.assertNotIn(address, offered)

        person = Partner.create({"name": "Ayse Hanim"})
        self.assertIn(person, Partner.search(self._contact_domain(person)))
        self.assertFalse(Partner.search(self._contact_domain(False)))

    def test_18_branch_customer_gets_the_head_office_contact(self):
        """A branch/delivery record as customer uses the head office contact.

        The contacts of a branch hang on the company above it, not on the
        branch record; the compute climbs to the ancestor and the selector
        offers the same set.
        """
        Partner = self.env["res.partner"]
        company = Partner.create({"name": "Head Office Company", "is_company": True})
        contact = Partner.create(
            {"name": "Head Office Contact", "parent_id": company.id, "type": "contact"}
        )
        branch = Partner.create(
            {"name": "Kadikoy Sube", "parent_id": company.id, "type": "delivery"}
        )
        operation = self.env["field.operation"].create(
            {
                "subject": "Branch Contact",
                "partner_id": branch.id,
                "address_id": branch.id,
            }
        )
        self.assertEqual(operation.contact_id, contact)
        self.assertEqual(operation.partner_root_id, company)

        offered = Partner.search(self._contact_domain(branch))
        self.assertIn(contact, offered)
        self.assertNotIn(company, offered)
        self.assertNotIn(branch, offered)
