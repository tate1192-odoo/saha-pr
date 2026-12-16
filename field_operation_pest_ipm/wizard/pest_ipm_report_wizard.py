# field_operation_pest_ipm/wizard/pest_ipm_report_wizard.py

from collections import defaultdict

from dateutil.relativedelta import relativedelta

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

GROUP_BY_SELECTION = [
    ("month", "Month"),
    ("quarter", "Quarter"),
    ("year", "Year"),
]


class FieldOperationPestIpmReportWizard(models.TransientModel):
    """Filters and aggregation of the IPM trend report.

    The wizard reads the IPM detections of the selected period; the analysis
    screens and the printed report share the same domain and grouping rules.
    """

    _name = "field.operation.pest.ipm.wizard"
    _description = "Pest Control IPM Trend Report"

    date_from = fields.Date(
        string="Start Date",
        required=True,
        default=lambda self: self._default_date_from(),
    )
    date_to = fields.Date(
        string="End Date",
        required=True,
        default=lambda self: self._default_date_to(),
    )
    site_ids = fields.Many2many(
        "field.operation.pest.site",
        string="Sites",
        help="Leave empty to report every site.",
    )
    pest_type_ids = fields.Many2many(
        "field.operation.pest.type",
        string="Pest Types",
        help="Leave empty to report every pest type.",
    )
    group_by = fields.Selection(
        GROUP_BY_SELECTION,
        string="Group By",
        default="month",
        required=True,
    )
    detection_count = fields.Integer(
        string="Detections",
        compute="_compute_counts",
    )
    exceedance_count = fields.Integer(
        string="Over Threshold",
        compute="_compute_counts",
    )

    @api.model
    def _default_date_from(self):
        today = fields.Date.context_today(self)
        return today.replace(day=1) - relativedelta(months=11)

    @api.model
    def _default_date_to(self):
        return fields.Date.context_today(self)

    @api.constrains("date_from", "date_to")
    def _check_period(self):
        for wizard in self:
            if (
                wizard.date_from
                and wizard.date_to
                and wizard.date_from > wizard.date_to
            ):
                raise ValidationError(
                    _("The end date cannot be before the start date.")
                )

    def _get_domain(self):
        """IPM detections of the selected period and filters."""
        self.ensure_one()
        domain = [
            ("detection_date", ">=", self.date_from),
            ("detection_date", "<=", self.date_to),
        ]
        if self.site_ids:
            domain.append(("site_id", "in", self.site_ids.ids))
        if self.pest_type_ids:
            domain.append(("pest_type_id", "in", self.pest_type_ids.ids))
        return domain

    @api.depends("date_from", "date_to", "site_ids", "pest_type_ids")
    def _compute_counts(self):
        detection_model = self.env["field.operation.pest.detection"]
        for wizard in self:
            domain = wizard._get_domain()
            wizard.detection_count = detection_model.search_count(domain)
            wizard.exceedance_count = detection_model.search_count(
                domain + [("is_over_threshold", "=", True)]
            )

    def _period_key(self, value):
        """Stable key of the period a grouped date belongs to."""
        if not value:
            return False
        if isinstance(value, str):
            value = fields.Date.from_string(value)
        if self.group_by == "year":
            return value.strftime("%Y")
        if self.group_by == "quarter":
            return f"{value.year}-Q{(value.month - 1) // 3 + 1}"
        return value.strftime("%Y-%m")

    def _period_label(self, key):
        if not key:
            return ""
        if self.group_by == "year":
            return key
        if self.group_by == "quarter":
            year, quarter = key.split("-Q")
            return f"Q{quarter} {year}"
        year, month = key.split("-")
        return f"{month}/{year}"

    def _period_keys(self):
        """Every period of the bounds, so a quiet month still shows as zero."""
        self.ensure_one()
        keys = []
        start = self.date_from.replace(day=1)
        if self.group_by == "quarter":
            quarter_month = ((start.month - 1) // 3) * 3 + 1
            start = start.replace(month=quarter_month)
        while start <= self.date_to:
            keys.append(self._period_key(start))
            if self.group_by == "year":
                start = start.replace(month=1, year=start.year + 1)
            elif self.group_by == "quarter":
                month = start.month + 3
                year = start.year + (month - 1) // 12
                start = start.replace(year=year, month=(month - 1) % 12 + 1)
            else:
                start = start + relativedelta(months=1)
        return keys

    def _get_period_totals(self, domain, granularity, keys):
        """Pest count and detection count of every period; empty stays zero."""
        period_counts = {key: 0 for key in keys}
        period_detections = {key: 0 for key in keys}
        for bucket, pest_count, detection_count in self.env[
            "field.operation.pest.detection"
        ]._read_group(domain, [granularity], ["count:sum", "__count"]):
            key = self._period_key(bucket)
            if key in period_counts:
                period_counts[key] = pest_count or 0
                period_detections[key] = detection_count
        return period_counts, period_detections

    def _get_type_breakdown(self, domain, granularity, keys):
        """Pest count per pest type and period."""
        detection_model = self.env["field.operation.pest.detection"]
        type_counts = defaultdict(lambda: defaultdict(int))
        type_detections = defaultdict(int)
        for (
            bucket,
            pest_type,
            pest_count,
            detection_count,
        ) in detection_model._read_group(
            domain,
            [granularity, "pest_type_id"],
            ["count:sum", "__count"],
        ):
            key = self._period_key(bucket)
            if key in keys and pest_type:
                type_counts[pest_type.id][key] += pest_count or 0
                type_detections[pest_type.id] += detection_count

        type_totals = {
            pest_type_id: sum(period_counts.values())
            for pest_type_id, period_counts in type_counts.items()
        }
        typed_total = sum(type_totals.values())
        rows = []
        for pest_type in self.env["field.operation.pest.type"].browse(
            list(type_totals)
        ):
            total = type_totals[pest_type.id]
            rows.append(
                {
                    "id": pest_type.id,
                    "name": pest_type.name,
                    "total": total,
                    "detections": type_detections[pest_type.id],
                    "share": round(100.0 * total / typed_total, 1)
                    if typed_total
                    else 0.0,
                    "counts": {key: type_counts[pest_type.id][key] for key in keys},
                }
            )
        rows.sort(key=lambda row: (-row["total"], row["name"]))
        return rows, typed_total

    def _get_exceedances(self, domain):
        """The most recent detections above their station threshold."""
        detections = self.env["field.operation.pest.detection"].search(
            domain + [("is_over_threshold", "=", True)],
            order="detection_date desc, count desc, id desc",
            limit=10,
        )
        return [
            {
                "date": detection.detection_date,
                "site": detection.site_id.name,
                "station": detection.station_id.name,
                "pest_type": detection.pest_type_id.name,
                "count": detection.count,
                "threshold": detection.activity_threshold,
            }
            for detection in detections
        ]

    def _get_trend_data(self):
        """Aggregate the period into the shape the PDF report renders."""
        self.ensure_one()
        detection_model = self.env["field.operation.pest.detection"]
        domain = self._get_domain()
        granularity = f"detection_date:{self.group_by}"
        keys = self._period_keys()
        period_counts, period_detections = self._get_period_totals(
            domain, granularity, keys
        )
        type_rows, typed_total = self._get_type_breakdown(domain, granularity, keys)
        exceedance_domain = domain + [("is_over_threshold", "=", True)]
        return {
            "periods": [
                {
                    "key": key,
                    "label": self._period_label(key),
                    "total": period_counts[key],
                    "detections": period_detections[key],
                }
                for key in keys
            ],
            "types": type_rows,
            "totals": {
                "count": sum(period_counts.values()),
                "detections": sum(period_detections.values()),
                "typed": typed_total,
                "exceedances": detection_model.search_count(exceedance_domain),
                "stations": len(
                    detection_model._read_group(domain, ["station_id"], ["__count"])
                ),
                "sites": len(
                    detection_model._read_group(domain, ["site_id"], ["__count"])
                ),
            },
            "exceedances": self._get_exceedances(domain),
            "scope": {
                "sites": ", ".join(self.site_ids.mapped("name")) or _("All sites"),
                "pest_types": ", ".join(self.pest_type_ids.mapped("name"))
                or _("All pest types"),
            },
        }

    def action_print_pdf(self):
        self.ensure_one()
        return self.env.ref(
            "field_operation_pest_ipm.action_report_pest_ipm_trend"
        ).report_action(self)
