# field_operation_pest_analysis/models/field_operation.py

from odoo import api, fields, models


class FieldOperation(models.Model):
    _inherit = "field.operation"

    pesticide_line_count = fields.Integer(
        string="Pesticide Lines",
        compute="_compute_pesticide_line_count",
        store=True,
        help="Number of pesticide lines recorded on the service. Used as a "
        "measure in the pest control analysis.",
    )

    @api.depends("pesticide_ids")
    def _compute_pesticide_line_count(self):
        for operation in self:
            operation.pesticide_line_count = len(operation.pesticide_ids)
