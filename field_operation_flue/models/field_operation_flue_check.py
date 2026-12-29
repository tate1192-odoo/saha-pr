# Part of Softteknik Bilişim. See LICENSE file for copyright and licensing details.

from odoo import fields, models

# The ten questions printed on the Baca Temizlik Raporu (IBD-10001).
FLUE_CHECK_ITEMS = [
    ("min_diameter", "Flue diameter min. 13 cm"),
    ("clearance", "At least 6 m away from the nearest tall obstacle"),
    ("cap", "Flue cap present"),
    ("ridge", "Flue exceeds the roof ridge by 0.80 m"),
    ("integrity", "No cracks, flaking or narrowing in the flue"),
    ("draft_test", "Flue draft test done / passed"),
    ("room_vent", "Vent present in the appliance room"),
    ("connection_insulation", "Connection point insulation done"),
    ("cleaned", "Flue cleaned"),
    ("suitable", "Flue suitable for use"),
]


class FieldOperationFlueCheck(models.Model):
    _name = "field.operation.flue.check"
    _description = "Flue Checklist Line"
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
    item = fields.Selection(
        FLUE_CHECK_ITEMS,
        string="Check",
        required=True,
    )
    result = fields.Selection(
        [
            ("yes", "Yes"),
            ("no", "No"),
        ],
        string="Result",
    )

    _operation_item_uniq = models.Constraint(
        "unique (operation_id, item)",
        "A checklist item can appear only once per operation!",
    )
