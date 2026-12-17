# field_operation_pest_ipm/models/field_operation_pest_type.py

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class FieldOperationPestType(models.Model):
    """Two-level pest type hierarchy used by the IPM analysis.

    The shared catalog (``field_operation_pest_common``) stays untouched; the
    subtype columns only exist while this module is installed. A subtype rolls
    up under its parent type in the IPM trend report and can be selected
    through its parent in the report wizard filter.
    """

    _inherit = "field.operation.pest.type"

    parent_id = fields.Many2one(
        "field.operation.pest.type",
        string="Parent Type",
        index=True,
        ondelete="restrict",
        help="Parent pest type; subtype rows roll up under this type in reports.",
    )
    child_ids = fields.One2many(
        "field.operation.pest.type",
        "parent_id",
        string="Subtypes",
    )

    @api.depends("name", "parent_id.name")
    def _compute_display_name(self):
        for pest_type in self:
            if pest_type.parent_id:
                pest_type.display_name = (
                    f"{pest_type.parent_id.name} / {pest_type.name}"
                )
            else:
                pest_type.display_name = pest_type.name or ""

    @api.constrains("parent_id")
    def _check_parent_depth(self):
        for pest_type in self:
            parent = pest_type.parent_id
            if not parent:
                continue
            if parent == pest_type:
                raise ValidationError(_("A pest type cannot be its own parent."))
            if parent.parent_id:
                raise ValidationError(
                    _(
                        "Pest subtypes are limited to two levels: "
                        "a subtype cannot have subtypes."
                    )
                )
