"""Smoke tests for the mobile demo seed written by the post_init_hook."""

from odoo.tests import TransactionCase, tagged


@tagged("field_operation_mobile_demo", "post_install", "-at_install")
class TestMobileDemo(TransactionCase):
    def test_demo_users_and_groups(self):
        Users = self.env["res.users"].sudo().with_context(active_test=False)
        worker = Users.search([("login", "=", "saha@demo.local")])
        worker2 = Users.search([("login", "=", "saha2@demo.local")])
        office = Users.search([("login", "=", "ofis@demo.local")])

        self.assertEqual(len(worker), 1)
        self.assertEqual(len(worker2), 1)
        self.assertEqual(len(office), 1)
        self.assertIn(
            self.env.ref("field_operation.service_group_worker"),
            worker.all_group_ids,
        )
        self.assertIn(
            self.env.ref("field_operation_forms.forms_user"),
            worker.all_group_ids,
        )
        self.assertIn(
            self.env.ref("field_operation.service_group_manager"),
            office.all_group_ids,
        )

    def test_demo_team_and_customers(self):
        team = self.env["field.operation.team"].search(
            [("name", "=", "DEMO Saha Ekibi")]
        )
        self.assertEqual(len(team), 1)
        self.assertTrue(team.team_members_ids)

        customers = self.env["res.partner"].search(
            [("name", "in", ["Marmara Gıda Sanayi A.Ş.", "Karadeniz Lojistik"])]
        )
        self.assertEqual(len(customers), 2)

    def test_demo_jobs_and_forms(self):
        operations = (
            self.env["field.operation"]
            .search([("subject", "!=", False)])
            .filtered(lambda op: op.team_id.name == "DEMO Saha Ekibi")
        )
        self.assertEqual(len(operations), 12)

        done = operations.filtered(lambda op: op.status == "done")
        self.assertEqual(len(done), 4)

        forms = self.env["field.operation.forms"].search(
            [("subject", "=like", "DEMO Servis Formu%")]
        )
        self.assertEqual(len(forms), 12)
        self.assertEqual(len(forms.filtered(lambda f: f.status == "completed")), 4)
        self.assertTrue(all(form.operation_id for form in forms))
