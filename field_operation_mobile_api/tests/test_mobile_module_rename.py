"""Tests for the field_operation_mobile → field_operation_mobile_api carry-over.

The pre_init_hook is the migration path for databases that installed the API
module under its old technical name (#117). These tests stage the two
situations the old name can appear in and pin that only the API installation
is migrated.
"""

from odoo.tests import TransactionCase, tagged

from ..hooks import NEW_MODULE, OLD_MODULE, pre_init_hook


@tagged("post_install", "-at_install")
class TestMobileModuleRename(TransactionCase):
    def _insert_old_module(self):
        self.env.cr.execute(
            """
            INSERT INTO ir_module_module (name, state, latest_version, author)
            VALUES (%s, 'installed', '19.0.1.3.0', 'Softteknik')
            RETURNING id
            """,
            (OLD_MODULE,),
        )
        return self.env.cr.fetchone()[0]

    def test_01_api_installation_moves_to_the_new_name(self):
        old_id = self._insert_old_module()
        # The API installation owned the cron xmlid; file the existing one
        # under the old module name to stage the pre-rename database state.
        self.env.cr.execute(
            """
            UPDATE ir_model_data
               SET module = %s
             WHERE module = %s
               AND model = 'ir.cron'
               AND name = 'ir_cron_push_send'
            """,
            (OLD_MODULE, NEW_MODULE),
        )
        base_id = self.env["ir.module.module"].search([("name", "=", "base")]).id
        self.env.cr.execute(
            """
            INSERT INTO ir_module_module_dependency (module_id, name)
            VALUES (%s, %s)
            """,
            (base_id, OLD_MODULE),
        )
        # update_list files every module row under base.module_<name>.
        self.env["ir.model.data"].create(
            {
                "module": "base",
                "name": f"module_{OLD_MODULE}",
                "model": "ir.module.module",
                "res_id": old_id,
                "noupdate": True,
            }
        )

        pre_init_hook(self.env)
        self.env.invalidate_all()

        # 1. the stale registration is gone
        self.assertFalse(
            self.env["ir.module.module"].search([("name", "=", OLD_MODULE)])
        )
        self.assertFalse(self.env["ir.module.module"].browse(old_id).exists())
        self.assertFalse(
            self.env["ir.model.data"].search_count(
                [
                    ("module", "=", "base"),
                    ("model", "=", "ir.module.module"),
                    ("name", "=", f"module_{OLD_MODULE}"),
                ]
            )
        )
        # 2. its records now belong to the new module (no duplicates)
        cron = self.env.ref(f"{NEW_MODULE}.ir_cron_push_send")
        data = self.env["ir.model.data"].search(
            [("model", "=", "ir.cron"), ("res_id", "=", cron.id)]
        )
        self.assertEqual(data.mapped("module"), [NEW_MODULE])
        # 3. dependents' dependency rows point at the new name
        self.assertFalse(
            self.env["ir.module.module.dependency"].search_count(
                [("module_id", "=", base_id), ("name", "=", OLD_MODULE)]
            )
        )
        self.assertEqual(
            self.env["ir.module.module.dependency"].search_count(
                [("module_id", "=", base_id), ("name", "=", NEW_MODULE)]
            ),
            1,
        )

    def test_02_pwa_installation_is_left_alone(self):
        # The /saha PWA module from the saha-mobil repo keeps the old name; a
        # database where that module owns it has none of the API xmlids.
        old_id = self._insert_old_module()
        menu = self.env.ref("base.menu_administration")
        self.env["ir.model.data"].create(
            {
                "module": OLD_MODULE,
                "name": "pwa_menu_root",
                "model": "ir.ui.menu",
                "res_id": menu.id,
            }
        )
        self.env["ir.model.data"].create(
            {
                "module": "base",
                "name": f"module_{OLD_MODULE}",
                "model": "ir.module.module",
                "res_id": old_id,
                "noupdate": True,
            }
        )

        pre_init_hook(self.env)
        self.env.invalidate_all()

        self.assertTrue(self.env["ir.module.module"].browse(old_id).exists())
        self.assertEqual(
            self.env["ir.model.data"].search_count(
                [("module", "=", OLD_MODULE), ("name", "=", "pwa_menu_root")]
            ),
            1,
        )
        self.assertEqual(
            self.env["ir.model.data"].search_count(
                [
                    ("module", "=", "base"),
                    ("model", "=", "ir.module.module"),
                    ("name", "=", f"module_{OLD_MODULE}"),
                ]
            ),
            1,
        )
