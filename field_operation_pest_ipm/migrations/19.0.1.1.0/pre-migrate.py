from odoo.tools import SQL


def migrate(cr, version):
    """Drop the full unique constraint; uniqueness is now active-row only."""
    if not version:
        return
    cr.execute(
        SQL(
            "ALTER TABLE field_operation_pest_site "
            "DROP CONSTRAINT IF EXISTS field_operation_pest_site_partner_name_uniq"
        )
    )
