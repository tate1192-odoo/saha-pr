# Part of Softteknik Bilişim. See LICENSE file for copyright and licensing details.

from odoo import fields, models


class FieldOperationType(models.Model):
    _inherit = "field.operation.type"

    type = fields.Selection(
        selection_add=[
            ("flue", "Flue Cleaning"),
        ],
    )
