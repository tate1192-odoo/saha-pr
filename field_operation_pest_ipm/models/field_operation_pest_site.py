# field_operation_pest_ipm/models/field_operation_pest_site.py

from odoo import _, api, fields, models


class FieldOperationPestSite(models.Model):
    _name = "field.operation.pest.site"
    _description = "Pest Control IPM Site"
    _order = "partner_id, name, id"

    name = fields.Char(string="Site Name", required=True)
    partner_id = fields.Many2one(
        "res.partner", string="Customer", required=True, index=True
    )
    address = fields.Char(
        string="Address", help="Site address or facility description."
    )
    floor_plan = fields.Binary(
        string="Floor Plan",
        attachment=True,
        help="Site sketch or floor plan used to place the monitoring stations.",
    )
    station_ids = fields.One2many(
        "field.operation.pest.station", "site_id", string="Monitoring Stations"
    )
    station_count = fields.Integer(string="Stations", compute="_compute_station_count")
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=True,
        index=True,
        default=lambda self: self.env.company,
    )
    active = fields.Boolean(string="Active", default=True)
    note = fields.Text(string="Notes")

    _partner_name_uniq = models.Constraint(
        "unique(partner_id, name)",
        "A site with this name already exists for the customer!",
    )

    @api.depends("station_ids")
    def _compute_station_count(self):
        for site in self:
            site.station_count = len(site.station_ids)

    def action_view_stations(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Monitoring Stations"),
            "res_model": "field.operation.pest.station",
            "view_mode": "list,form",
            "domain": [("site_id", "=", self.id)],
            "context": {"default_site_id": self.id},
        }
