# field_operation_pest_ipm/models/field_operation_pest_site.py

from odoo import _, api, fields, models
from odoo.exceptions import UserError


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
    capa_ids = fields.One2many(
        "field.operation.pest.capa", "site_id", string="CAPA Actions"
    )
    capa_count = fields.Integer(
        string="CAPA Actions", compute="_compute_capa_count"
    )
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=True,
        index=True,
        default=lambda self: self.env.company,
    )
    active = fields.Boolean(string="Active", default=True)
    note = fields.Text(string="Notes")

    _partner_name_active_uniq = models.UniqueIndex(
        "(partner_id, name) WHERE active IS TRUE",
        "A site with this name already exists for the customer!",
    )

    @api.depends("station_ids")
    def _compute_station_count(self):
        for site in self:
            site.station_count = len(site.station_ids)

    @api.depends("capa_ids")
    def _compute_capa_count(self):
        for site in self:
            site.capa_count = len(site.capa_ids)

    def unlink(self):
        stations = self.env["field.operation.pest.station"].with_context(
            active_test=False
        )
        if stations.search_count([("site_id", "in", self.ids)]):
            raise UserError(
                _(
                    "Sites that still own monitoring stations cannot be deleted; "
                    "archive the site instead."
                )
            )
        capas = self.env["field.operation.pest.capa"]
        if capas.search_count([("site_id", "in", self.ids)]):
            raise UserError(
                _(
                    "Sites that still carry CAPA actions cannot be deleted; "
                    "archive the site instead."
                )
            )
        return super().unlink()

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

    def action_view_capas(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("CAPA Actions"),
            "res_model": "field.operation.pest.capa",
            "view_mode": "list,form",
            "domain": [("site_id", "=", self.id)],
            "context": {"default_site_id": self.id},
        }
