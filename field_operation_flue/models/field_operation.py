# Part of Softteknik Bilişim. See LICENSE file for copyright and licensing details.

from odoo import api, fields, models

from .field_operation_flue_check import FLUE_CHECK_ITEMS

FLUE_SERVICE = "flue"


class FieldOperation(models.Model):
    _inherit = "field.operation"

    flue_no = fields.Char(
        string="Report No",
        copy=False,
        readonly=True,
        index=True,
        help="Assigned from the field.flue sequence when the service type is flue.",
    )
    flue_authorization_no = fields.Char(string="Authorization Certificate No")
    flue_gas_installation_no = fields.Char(string="Gas Installation No")
    flue_category = fields.Selection(
        [
            ("heating", "Heating System Flue"),
            ("cooking", "Cooking System Flue"),
        ],
        string="Flue Category",
    )
    flue_heating_device = fields.Selection(
        [
            ("combi", "Combi"),
            ("water_heater", "Water Heater"),
            ("boiler", "Boiler"),
            ("stove", "Stove"),
            ("fireplace", "Fireplace"),
        ],
        string="Heating Device",
    )
    flue_fuel_type = fields.Selection(
        [
            ("natural_gas", "Natural Gas"),
            ("lpg", "LPG"),
            ("coal", "Coal"),
            ("wood", "Wood"),
            ("fuel_oil", "Fuel Oil"),
            ("other", "Other"),
        ],
        string="Fuel Type",
    )
    flue_type = fields.Selection(
        [
            ("single", "Single Flue"),
            ("independent", "Independent Flue"),
            ("shared", "Shared (Shunt) Flue"),
            ("central", "Central Flue"),
            ("cascade", "Cascade Flue"),
        ],
        string="Flue Type",
    )
    flue_structure = fields.Selection(
        [
            ("metal", "Metal"),
            ("brick", "Brick"),
            ("concrete", "Concrete"),
            ("ceramic", "Ceramic"),
            ("plastic", "Plastic"),
            ("composite_liner", "Composite Liner"),
        ],
        string="Flue Structure",
    )
    flue_line_ids = fields.One2many(
        "field.operation.flue.line",
        "operation_id",
        string="Flue Measurements",
    )
    flue_check_ids = fields.One2many(
        "field.operation.flue.check",
        "operation_id",
        string="Flue Checklist",
    )
    flue_next_cleaning_date = fields.Date(string="Next Cleaning")
    flue_work_not_done = fields.Text(string="Work Not Done and Reasons")
    flue_vehicle_plate = fields.Char(string="Vehicle Plate")
    flue_officer_cert_no = fields.Char(string="Officer Certificate No")
    flue_officer_cert_valid_until = fields.Date(
        string="Officer Certificate Valid Until"
    )
    flue_officer_phone = fields.Char(string="Officer Phone")

    @api.model
    def _is_flue_service(self, service_type_id):
        if not service_type_id:
            return False
        service_type = self.env["field.operation.type"].browse(service_type_id)
        return service_type.type == FLUE_SERVICE

    def _ensure_flue_checklist(self):
        """Load the ten report questions on flue operations."""
        check_model = self.env["field.operation.flue.check"]
        for operation in self:
            if operation.service_type_id.type != FLUE_SERVICE:
                continue
            existing = set(operation.flue_check_ids.mapped("item"))
            values = [
                {
                    "operation_id": operation.id,
                    "sequence": sequence,
                    "item": item,
                }
                for sequence, (item, _label) in enumerate(FLUE_CHECK_ITEMS, 1)
                if item not in existing
            ]
            if values:
                check_model.create(values)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if self._is_flue_service(vals.get("service_type_id")):
                vals["flue_no"] = (
                    self.env["ir.sequence"].next_by_code("field.flue") or "/"
                )
        operations = super().create(vals_list)
        operations._ensure_flue_checklist()
        return operations

    def write(self, vals):
        res = super().write(vals)
        if "service_type_id" in vals:
            operations = self.filtered(
                lambda operation: operation.service_type_id.type == FLUE_SERVICE
                and not operation.flue_no
            )
            for operation in operations:
                operation.flue_no = (
                    self.env["ir.sequence"].next_by_code("field.flue") or "/"
                )
            self._ensure_flue_checklist()
        return res
