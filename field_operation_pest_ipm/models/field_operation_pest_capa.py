# field_operation_pest_ipm/models/field_operation_pest_capa.py

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

CAPA_TYPE_SELECTION = [
    ("corrective", "Corrective"),
    ("preventive", "Preventive"),
]

CAPA_STATE_SELECTION = [
    ("open", "Open"),
    ("in_progress", "In Progress"),
    ("done", "Done"),
    ("verified", "Verified"),
    ("cancelled", "Cancelled"),
]

EFFECTIVENESS_SELECTION = [
    ("pending", "Pending"),
    ("effective", "Effective"),
    ("not_effective", "Not Effective"),
]

CLOSED_STATES = ("done", "verified", "cancelled")


class FieldOperationPestCapa(models.Model):
    """Corrective / preventive action of the pest control IPM program.

    BRCGS and IFS audits expect the trend analysis to end in recorded
    actions: what was found, what was done, who owns it and whether the
    action actually worked. Each record follows one problem from its opening
    to its effectiveness verification.
    """

    _name = "field.operation.pest.capa"
    _description = "Pest Control CAPA Action"
    _order = "date_open desc, id desc"

    name = fields.Char(
        string="Reference",
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _("New"),
        index=True,
    )
    site_id = fields.Many2one(
        "field.operation.pest.site",
        string="Site",
        required=True,
        ondelete="restrict",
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
    station_id = fields.Many2one(
        "field.operation.pest.station",
        string="Station",
        ondelete="set null",
        index=True,
    )
    detection_id = fields.Many2one(
        "field.operation.pest.detection",
        string="Detection",
        ondelete="set null",
        index=True,
    )
    action_type = fields.Selection(
        CAPA_TYPE_SELECTION,
        string="Action Type",
        required=True,
        default="corrective",
    )
    problem = fields.Text(string="Problem", required=True)
    root_cause = fields.Text(string="Root Cause")
    action_plan = fields.Text(string="Action Plan", required=True)
    responsible_id = fields.Many2one(
        "res.users",
        string="Responsible",
        default=lambda self: self.env.user,
        index=True,
    )
    date_open = fields.Date(
        string="Opened On",
        required=True,
        default=fields.Date.context_today,
        index=True,
    )
    date_deadline = fields.Date(string="Due Date", index=True)
    date_closed = fields.Date(string="Closed On", index=True)
    state = fields.Selection(
        CAPA_STATE_SELECTION,
        string="Status",
        required=True,
        default="open",
        index=True,
    )
    effectiveness = fields.Selection(
        EFFECTIVENESS_SELECTION,
        string="Effectiveness",
        required=True,
        default="pending",
    )
    verified_by = fields.Many2one("res.users", string="Verified By")
    verification_date = fields.Date(string="Verification Date")
    verification_note = fields.Text(string="Verification Note")
    is_overdue = fields.Boolean(
        string="Overdue",
        compute="_compute_is_overdue",
        search="_search_is_overdue",
    )

    @api.depends("date_deadline", "state")
    def _compute_is_overdue(self):
        today = fields.Date.context_today(self)
        for capa in self:
            capa.is_overdue = bool(
                capa.date_deadline
                and capa.date_deadline < today
                and capa.state not in CLOSED_STATES
            )

    def _search_is_overdue(self, operator, value):
        today = fields.Date.context_today(self)
        overdue = [
            ("date_deadline", "!=", False),
            ("date_deadline", "<", today),
            ("state", "not in", list(CLOSED_STATES)),
        ]
        not_overdue = [
            "|",
            ("date_deadline", "=", False),
            "|",
            ("date_deadline", ">=", today),
            ("state", "in", list(CLOSED_STATES)),
        ]
        if operator in ("in", "not in"):
            values = set(value or [])
            if values >= {True, False}:
                return [] if operator == "in" else [(0, "=", 1)]
            want = (True in values) if operator == "in" else (True not in values)
        elif operator in ("=", "!="):
            want = (operator == "=" and bool(value)) or (
                operator == "!=" and not value
            )
        else:
            return []
        return overdue if want else not_overdue

    @api.constrains("site_id", "station_id", "detection_id")
    def _check_links_belong_to_site(self):
        for capa in self:
            if capa.station_id and capa.station_id.site_id != capa.site_id:
                raise ValidationError(
                    _("The station must belong to the selected site.")
                )
            if capa.detection_id and capa.detection_id.site_id != capa.site_id:
                raise ValidationError(
                    _("The detection must belong to the selected site.")
                )

    @api.constrains(
        "date_open",
        "date_deadline",
        "date_closed",
        "verification_date",
        "verified_by",
        "effectiveness",
        "state",
    )
    def _check_dates_and_verification(self):
        for capa in self:
            if capa.date_deadline and capa.date_deadline < capa.date_open:
                raise ValidationError(
                    _("The due date cannot be before the opening date.")
                )
            if capa.date_closed and capa.date_closed < capa.date_open:
                raise ValidationError(
                    _("The closing date cannot be before the opening date.")
                )
            if capa.verification_date and capa.verification_date < capa.date_open:
                raise ValidationError(
                    _("The verification date cannot be before the opening date.")
                )
            verification_complete = bool(
                capa.verification_date
                and capa.verified_by
                and capa.effectiveness != "pending"
            )
            verification_touched = bool(
                capa.verification_date
                or capa.verified_by
                or capa.effectiveness != "pending"
            )
            if verification_touched and not verification_complete:
                raise ValidationError(
                    _(
                        "Effectiveness verification needs the verification"
                        " date, verifier and result together."
                    )
                )
            if capa.state == "verified" and not verification_complete:
                raise ValidationError(
                    _(
                        "A verified action needs a verification date, verifier"
                        " and effectiveness result."
                    )
                )
            if capa.state in ("done", "verified") and not capa.date_closed:
                raise ValidationError(
                    _(
                        "A completed or verified action needs a closing date."
                    )
                )
            if capa.state == "open" and capa.date_closed:
                raise ValidationError(
                    _("An open action cannot have a closing date.")
                )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", _("New")) == _("New"):
                vals["name"] = self.env["ir.sequence"].next_by_code(
                    "field.pest.capa"
                ) or _("New")
        return super().create(vals_list)
