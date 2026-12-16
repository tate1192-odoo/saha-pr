# field_operation_pest_ipm/models/field_operation_pest_station.py

import base64
from io import BytesIO

import qrcode

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

STATION_TYPES = [
    ("bait", "Bait Station"),
    ("glue", "Glue Board"),
    ("light", "Light Trap"),
    ("pheromone", "Pheromone Trap"),
    ("other", "Other"),
]


class FieldOperationPestStation(models.Model):
    _name = "field.operation.pest.station"
    _description = "Pest Control Monitoring Station"
    _order = "site_id, name, id"

    name = fields.Char(
        string="Reference",
        required=True,
        copy=False,
        index=True,
        default=lambda self: _("New"),
    )
    site_id = fields.Many2one(
        "field.operation.pest.site",
        string="Site",
        required=True,
        ondelete="cascade",
        index=True,
    )
    partner_id = fields.Many2one(
        "res.partner",
        string="Customer",
        related="site_id.partner_id",
        store=True,
        index=True,
    )
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        related="site_id.company_id",
        store=True,
        index=True,
    )
    station_type = fields.Selection(
        STATION_TYPES, string="Station Type", required=True, default="bait"
    )
    location = fields.Char(
        string="Location",
        help="Zone, floor or wall description of the monitoring station.",
    )
    position_x = fields.Float(
        string="Position X (%)",
        digits=(5, 1),
        help="Horizontal position of the station on the site floor plan, in percent.",
    )
    position_y = fields.Float(
        string="Position Y (%)",
        digits=(5, 1),
        help="Vertical position of the station on the site floor plan, in percent.",
    )
    activity_threshold = fields.Integer(
        string="Activity Threshold",
        default=0,
        required=True,
        help="Detections with a count above this threshold are flagged. Zero flags "
        "any detection.",
    )
    target_pest_type_ids = fields.Many2many(
        "field.operation.pest.type", string="Target Pest Types"
    )
    active = fields.Boolean(string="Active", default=True)
    detection_ids = fields.One2many(
        "field.operation.pest.detection", "station_id", string="Detections"
    )
    detection_count = fields.Integer(
        string="Detections", compute="_compute_detection_count"
    )
    qr_data = fields.Char(string="QR Data", compute="_compute_qr_code", store=True)
    qr_code = fields.Binary(
        string="QR Code", compute="_compute_qr_code", store=True, attachment=True
    )
    note = fields.Text(string="Notes")

    _activity_threshold_positive = models.Constraint(
        "CHECK(activity_threshold >= 0)",
        "Activity threshold cannot be negative!",
    )

    @api.depends("detection_ids")
    def _compute_detection_count(self):
        for station in self:
            station.detection_count = len(station.detection_ids)

    @api.depends("name")
    def _compute_qr_code(self):
        for station in self:
            data = (
                f"IPM-STATION:{station.name}"
                if station.name and station.name != _("New")
                else False
            )
            station.qr_data = data
            if not data:
                station.qr_code = False
                continue
            qr = qrcode.QRCode(version=1, box_size=6, border=2)
            qr.add_data(data)
            qr.make(fit=True)
            image = qr.make_image(fill_color="black", back_color="white")
            buffer = BytesIO()
            image.save(buffer, format="PNG")
            station.qr_code = base64.b64encode(buffer.getvalue())

    @api.constrains("position_x", "position_y")
    def _check_position(self):
        for station in self:
            if not 0.0 <= station.position_x <= 100.0 or not (
                0.0 <= station.position_y <= 100.0
            ):
                raise ValidationError(
                    _("Station position must be between 0 and 100 percent.")
                )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", _("New")) == _("New"):
                vals["name"] = self.env["ir.sequence"].next_by_code(
                    "field.pest.station"
                ) or _("New")
        return super().create(vals_list)

    def action_view_detections(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Detections"),
            "res_model": "field.operation.pest.detection",
            "view_mode": "list,form",
            "domain": [("station_id", "=", self.id)],
            "context": {"default_station_id": self.id},
        }
