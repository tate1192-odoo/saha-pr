# field_operation_pest_analysis/models/field_operation_pesticide.py

from odoo import fields, models


class FieldOperationPesticide(models.Model):
    _inherit = "field.operation.pesticide"

    report_date = fields.Date(
        string="Report Date",
        related="operation_id.report_date",
        store=True,
        index=True,
        help="Calendar day of the service, copied from the operation so the "
        "pesticide lines can be grouped by period in the analysis views.",
    )
    team_id = fields.Many2one(
        related="operation_id.team_id",
        string="Service Team",
        store=True,
        help="Service team of the operation; used to filter the consumption "
        "analysis by team.",
    )
