# field_operation_pest_ipm/models/field_operation_pest_detection.py

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

SEVERITY_SELECTION = [
    ("low", "Low"),
    ("medium", "Medium"),
    ("high", "High"),
]


class FieldOperationPestDetection(models.Model):
    _name = "field.operation.pest.detection"
    _description = "Pest Control IPM Detection"
    _order = "detection_date desc, id desc"

    name = fields.Char(string="Summary", compute="_compute_name", store=True)
    station_id = fields.Many2one(
        "field.operation.pest.station",
        string="Station",
        required=True,
        ondelete="cascade",
        index=True,
    )
    site_id = fields.Many2one(
        "field.operation.pest.site",
        string="Site",
        related="station_id.site_id",
        store=True,
        index=True,
    )
    partner_id = fields.Many2one(
        "res.partner",
        string="Customer",
        related="station_id.partner_id",
        store=True,
        index=True,
    )
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        related="station_id.company_id",
        store=True,
        index=True,
    )
    operation_id = fields.Many2one(
        "field.operation",
        string="Service",
        ondelete="set null",
        index=True,
        help="Field operation during which the detection was recorded.",
    )
    pest_type_id = fields.Many2one(
        "field.operation.pest.type",
        string="Pest Type",
        required=True,
        index=True,
    )
    detection_date = fields.Date(
        string="Detection Date",
        required=True,
        default=fields.Date.context_today,
        index=True,
    )
    count = fields.Integer(
        string="Count",
        required=True,
        default=1,
        aggregator="sum",
        help="Number of pests observed at the station.",
    )
    activity_threshold = fields.Integer(
        string="Threshold",
        readonly=True,
        copy=False,
        index=True,
        help="Station activity threshold at the time the detection was recorded; "
        "later station threshold changes do not rewrite history.",
    )
    is_over_threshold = fields.Boolean(
        string="Over Threshold",
        compute="_compute_is_over_threshold",
        store=True,
        index=True,
    )
    severity = fields.Selection(
        SEVERITY_SELECTION,
        string="Severity",
        default="medium",
        required=True,
    )
    action_taken = fields.Text(string="Action Taken")
    recommendation = fields.Text(string="Recommendation")
    photo = fields.Binary(string="Photo", attachment=True)
    latitude = fields.Float(string="Latitude", digits=(10, 7))
    longitude = fields.Float(string="Longitude", digits=(10, 7))
    note = fields.Text(string="Notes")

    @api.depends("station_id.name", "pest_type_id.name", "detection_date")
    def _compute_name(self):
        for detection in self:
            parts = [
                detection.station_id.name,
                detection.pest_type_id.name,
                str(detection.detection_date) if detection.detection_date else False,
            ]
            detection.name = " - ".join(str(part) for part in parts if part) or _(
                "Detection"
            )

    @api.depends("count", "activity_threshold")
    def _compute_is_over_threshold(self):
        for detection in self:
            detection.is_over_threshold = detection.count > detection.activity_threshold

    @api.constrains("count")
    def _check_count(self):
        for detection in self:
            if detection.count <= 0:
                raise ValidationError(_("Detection count must be greater than zero."))

    @api.constrains("operation_id")
    def _check_operation_service_type(self):
        for detection in self:
            service = detection.operation_id
            if service and service.service_type_id.type != "pest":
                raise ValidationError(
                    _("The linked service must be a pest control service.")
                )

    @api.model_create_multi
    def create(self, vals_list):
        """Snapshot the station threshold so later threshold edits keep history."""
        station_model = self.env["field.operation.pest.station"]
        for vals in vals_list:
            if "activity_threshold" not in vals and vals.get("station_id"):
                station = station_model.browse(vals["station_id"])
                vals["activity_threshold"] = station.activity_threshold
        return super().create(vals_list)

    def write(self, vals):
        """Re-snapshot the threshold when a detection moves to another station.

        The historical snapshot protects a detection from later threshold
        edits on the SAME station; correcting the station itself must also
        correct the threshold, otherwise the detection keeps comparing its
        count with the previous station's threshold.
        """
        if vals.get("station_id") and "activity_threshold" not in vals:
            new_station = self.env["field.operation.pest.station"].browse(
                vals["station_id"]
            )
            moved = self.filtered(
                lambda detection: detection.station_id != new_station
            )
            remaining = self - moved
            if remaining:
                super(
                    FieldOperationPestDetection, remaining
                ).write(vals)
            if not moved:
                return True
            vals = dict(
                vals, activity_threshold=new_station.activity_threshold
            )
        return super().write(vals)
