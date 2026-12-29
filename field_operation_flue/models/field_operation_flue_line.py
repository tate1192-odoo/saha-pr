# Part of Softteknik Bilişim. See LICENSE file for copyright and licensing details.

from odoo import fields, models


class FieldOperationFlueLine(models.Model):
    _name = "field.operation.flue.line"
    _description = "Flue Measurement Line"
    _order = "sequence, id"

    sequence = fields.Integer(default=10)
    operation_id = fields.Many2one(
        "field.operation",
        string="Operation",
        required=True,
        ondelete="cascade",
        index=True,
    )
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        related="operation_id.company_id",
        store=True,
        index=True,
    )
    system = fields.Selection(
        [
            ("hood", "Hood"),
            ("horizontal_duct", "Horizontal Duct"),
            ("vertical_duct", "Vertical Duct"),
            ("fan", "Fan"),
            ("control_cover", "Control Cover"),
            ("filter", "Filter"),
            ("oven", "Oven"),
            ("other", "Other"),
        ],
        string="System",
        required=True,
        default="hood",
    )
    measure = fields.Char(
        string="Measure",
        help="Free text as written on the report, for example 3+1 MT.",
    )
    quantity = fields.Integer(string="Qty", default=1)
    note = fields.Char()
