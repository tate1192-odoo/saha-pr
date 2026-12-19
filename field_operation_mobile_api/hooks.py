"""Carry an existing installation over from the old technical module name.

#117 renamed the token/push API module from ``field_operation_mobile`` to
``field_operation_mobile_api`` because the old name collided with the /saha
PWA module living in the saha-mobil repo. Databases that installed the API
before the rename still register it under the old name: the module row, the
XMLIDs of its models/ACLs/crons and the dependency rows of its dependents
(field_operation_forms_mobile, field_operation_mobile_demo) all point at a
module that no longer exists in the addons path. Installing the new module
next to those leftovers would create a second set of crons and access rules
while leaving the old ones orphaned.

``pre_init_hook`` moves that ownership before the new module loads its data so
its XML files update the existing records in place. Only the module row, the
XMLIDs and the dependency rows change: models (``field.operation.mobile.*``)
and tables keep their names, so no table or column moves.

The old technical name is still a legitimate module name for the /saha PWA
module from the saha-mobil repo. A database where that PWA module is the one
registered under the old name must be left alone, so the migration only runs
when the old module's XMLIDs include data only the API module defines.
"""

from odoo.tools import SQL

OLD_MODULE = "field_operation_mobile"
NEW_MODULE = "field_operation_mobile_api"

#: XMLIDs present only in an API installation; the PWA module defines none of
#: them. Any single hit proves the old module row belongs to the API.
API_MARKER_XMLIDS = (
    "model_field_operation_mobile_token",
    "model_field_operation_mobile_request",
    "model_field_operation_mobile_login_attempt",
    "access_mobile_token_system",
    "access_mobile_request_system",
    "ir_cron_purge_mobile_requests",
    "ir_cron_push_send",
    "ir_cron_push_purge",
)


def _owns_api_data(env):
    """True when the old module row carries the API module's data."""
    env.cr.execute(
        SQL(
            """
            SELECT 1
              FROM ir_model_data
             WHERE module = %s
               AND name = ANY(%s)
             LIMIT 1
            """,
            OLD_MODULE,
            list(API_MARKER_XMLIDS),
        )
    )
    return bool(env.cr.fetchone())


def migrate_old_module(env):
    """Hand the old API module's registration over to the new name."""
    env.cr.execute(
        SQL("SELECT 1 FROM ir_module_module WHERE name = %s", OLD_MODULE)
    )
    if not env.cr.fetchone() or not _owns_api_data(env):
        return

    # XMLIDs move first: once the new module's XML files run they find their
    # records under the new module and update them instead of duplicating
    # crons, access rules and model entries.
    env.cr.execute(
        SQL(
            "UPDATE ir_model_data SET module = %s WHERE module = %s",
            NEW_MODULE,
            OLD_MODULE,
        )
    )
    # Dependents installed before the rename still list the old name in
    # ir_module_module_dependency; without this their dependency check fails
    # because the old module is gone from the addons path.
    env.cr.execute(
        SQL(
            "UPDATE ir_module_module_dependency SET name = %s WHERE name = %s",
            NEW_MODULE,
            OLD_MODULE,
        )
    )
    # Drop the stale registration; the foreign keys on ir_module_module
    # cascade into ir_model_constraint / ir_model_relation, which the new
    # module rebuilds from its models.
    env.cr.execute(
        SQL("DELETE FROM ir_module_module WHERE name = %s", OLD_MODULE)
    )
    # update_list already registered the new module under its own
    # base.module_* xmlid; the old one would stay behind pointing at the
    # deleted row.
    env.cr.execute(
        SQL(
            """
            DELETE FROM ir_model_data
             WHERE module = 'base'
               AND model = 'ir.module.module'
               AND name = %s
            """,
            "module_" + OLD_MODULE,
        )
    )


def pre_init_hook(env):
    migrate_old_module(env)
