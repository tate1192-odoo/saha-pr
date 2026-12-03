# field_operation_pest_analysis/wizard/pest_trend_wizard.py

from collections import defaultdict

from dateutil.relativedelta import relativedelta

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

GROUP_BY_SELECTION = [
    ("month", "Month"),
    ("quarter", "Quarter"),
    ("year", "Year"),
]


class FieldOperationPestTrendWizard(models.TransientModel):
    """Filters and aggregation of the pest control trend report.

    The wizard only reads pest services and their pesticide lines; the PDF
    report is rendered from the data it returns, so the analysis screens and
    the printed report share one aggregation logic.
    """

    _name = "field.operation.pest.trend.wizard"
    _description = "Pest Control Trend Report"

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
    team_ids = fields.Many2many(
        "field.operation.team",
        string="Teams",
        help="Leave empty to report every team.",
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
    include_cancelled = fields.Boolean(
        string="Include Cancelled",
        help="Cancelled services are left out of the analysis by default.",
    )
    operation_count = fields.Integer(
        string="Services in Scope",
        compute="_compute_operation_count",
    )
    unclassified_count = fields.Integer(
        string="Without Pest Type",
        compute="_compute_operation_count",
        help="Pest services of the period with no pest type. They are counted "
        "in the service total but cannot appear in the pest type breakdown.",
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
        """Pest services of the selected period, cancelled ones optional."""
        self.ensure_one()
        domain = [
            ("report_date", ">=", self.date_from),
            ("report_date", "<=", self.date_to),
            ("service_type_id.type", "=", "pest"),
        ]
        if not self.include_cancelled:
            domain.append(("status", "!=", "cancel"))
        if self.team_ids:
            domain.append(("team_id", "in", self.team_ids.ids))
        if self.pest_type_ids:
            domain.append(("pest_type_ids", "in", self.pest_type_ids.ids))
        return domain

    def _get_pesticide_domain(self):
        """Pesticide lines of the same services as :meth:`_get_domain`."""
        self.ensure_one()
        domain = [
            ("report_date", ">=", self.date_from),
            ("report_date", "<=", self.date_to),
            ("operation_id.service_type_id.type", "=", "pest"),
        ]
        if not self.include_cancelled:
            domain.append(("status", "!=", "cancel"))
        if self.team_ids:
            domain.append(("team_id", "in", self.team_ids.ids))
        if self.pest_type_ids:
            domain.append(("operation_id.pest_type_ids", "in", self.pest_type_ids.ids))
        return domain

    @api.depends(
        "date_from",
        "date_to",
        "team_ids",
        "pest_type_ids",
        "include_cancelled",
    )
    def _compute_operation_count(self):
        operation_model = self.env["field.operation"]
        for wizard in self:
            domain = wizard._get_domain()
            wizard.operation_count = operation_model.search_count(domain)
            wizard.unclassified_count = operation_model.search_count(
                domain + [("pest_type_ids", "=", False)]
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
        """Service count of every period; a period without a service stays 0."""
        totals = {key: 0 for key in keys}
        for bucket, count in self.env["field.operation"]._read_group(
            domain, [granularity], ["__count"]
        ):
            key = self._period_key(bucket)
            if key in totals:
                totals[key] = count
        return totals

    def _get_type_breakdown(self, domain, granularity, keys):
        """Services per pest type and period, plus the total of the type rows.

        A service with two pest types is counted once under each type, so the
        type rows add up to more than the service total; the report shows the
        two figures side by side and never mixes them.
        """
        operation_model = self.env["field.operation"]
        type_counts = defaultdict(lambda: defaultdict(int))
        for bucket, pest_type, count in operation_model._read_group(
            domain, [granularity, "pest_type_ids"], ["__count"]
        ):
            key = self._period_key(bucket)
            if key in keys and pest_type:
                type_counts[pest_type.id][key] += count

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
                    "share": round(100.0 * total / typed_total, 1)
                    if typed_total
                    else 0.0,
                    "counts": {key: type_counts[pest_type.id][key] for key in keys},
                }
            )
        rows.sort(key=lambda row: (-row["total"], row["name"]))
        return rows, typed_total

    def _get_recurrence(self, domain):
        """Customer recurrence inside the period and history before it."""
        operation_model = self.env["field.operation"]
        partner_counts = defaultdict(int)
        partner_days = defaultdict(set)
        without_partner = 0
        for partner, day, count in operation_model._read_group(
            domain, ["partner_id", "report_date:day"], ["__count"]
        ):
            if not partner:
                without_partner += count
                continue
            partner_counts[partner.id] += count
            if day:
                partner_days[partner.id].add(day)

        customer_ids = list(partner_counts)
        returning_ids = set()
        if customer_ids:
            # Cancelled visits do not create a history: a customer whose only
            # earlier visit was cancelled is reported as new.
            history = operation_model._read_group(
                [
                    ("service_type_id.type", "=", "pest"),
                    ("status", "!=", "cancel"),
                    ("partner_id", "in", customer_ids),
                    ("report_date", "<", self.date_from),
                ],
                ["partner_id"],
                ["__count"],
            )
            returning_ids = {partner.id for partner, _count in history if partner}

        gaps = []
        for days in partner_days.values():
            ordered = sorted(days)
            if len(ordered) > 1:
                gaps.append((ordered[-1] - ordered[0]).days / (len(ordered) - 1))
        customers = len(customer_ids)
        repeat_customers = sum(1 for count in partner_counts.values() if count > 1)
        returning_customers = len(returning_ids.intersection(customer_ids))
        return {
            "customers": customers,
            "without_partner": without_partner,
            "repeat_customers": repeat_customers,
            "repeat_rate": round(100.0 * repeat_customers / customers, 1)
            if customers
            else 0.0,
            "returning_customers": returning_customers,
            "new_customers": customers - returning_customers,
            "avg_gap_days": round(sum(gaps) / len(gaps), 1) if gaps else 0.0,
            "top_partners": self._get_top_partners(
                partner_counts, partner_days, returning_ids
            ),
        }

    def _get_pesticide_data(self, keys, granularity):
        """Product quantities and line counts of the period."""
        pesticide_model = self.env["field.operation.pesticide"]
        domain = self._get_pesticide_domain()
        product_totals = {}
        for product, uom, qty, line_count in pesticide_model._read_group(
            domain,
            ["product_id", "product_uom"],
            ["product_qty:sum", "__count"],
        ):
            if product:
                product_totals[(product.id, uom.id)] = (qty, line_count)

        products = {
            product.id: product
            for product in self.env["product.product"].browse(
                [product_id for product_id, _uom_id in product_totals]
            )
        }
        uoms = {
            uom.id: uom
            for uom in self.env["uom.uom"].browse(
                [uom_id for _product_id, uom_id in product_totals]
            )
        }
        rows = []
        for (product_id, uom_id), (qty, line_count) in product_totals.items():
            product = products[product_id]
            rows.append(
                {
                    "name": product.display_name,
                    "uom": uoms[uom_id].name or "",
                    "qty": round(qty, 2),
                    "lines": line_count,
                }
            )
        rows.sort(key=lambda row: (-row["qty"], row["name"], row["uom"]))

        period_lines = {key: 0 for key in keys}
        for bucket, line_count in pesticide_model._read_group(
            domain, [granularity], ["__count"]
        ):
            key = self._period_key(bucket)
            if key in period_lines:
                period_lines[key] = line_count
        return {
            "products": rows,
            "periods": [
                {"label": self._period_label(key), "lines": count}
                for key, count in period_lines.items()
            ],
            "lines": sum(period_lines.values()),
        }

    def _get_trend_data(self):
        """Aggregate the period into the shape the PDF report renders."""
        self.ensure_one()
        operation_model = self.env["field.operation"]
        domain = self._get_domain()
        granularity = f"report_date:{self.group_by}"
        keys = self._period_keys()

        period_totals = self._get_period_totals(domain, granularity, keys)
        type_rows, typed_total = self._get_type_breakdown(domain, granularity, keys)
        return {
            "periods": [
                {
                    "key": key,
                    "label": self._period_label(key),
                    "total": period_totals[key],
                }
                for key in keys
            ],
            "types": type_rows,
            "totals": {
                "services": sum(period_totals.values()),
                "typed": typed_total,
            },
            "recurrence": self._get_recurrence(domain),
            "pesticides": self._get_pesticide_data(keys, granularity),
            "quality": {
                "unclassified": operation_model.search_count(
                    domain + [("pest_type_ids", "=", False)]
                ),
                "without_pesticide": operation_model.search_count(
                    domain + [("pesticide_ids", "=", False)]
                ),
            },
        }

    def _get_top_partners(self, partner_counts, partner_days, returning_ids):
        """The ten customers with the most pest services in the period."""
        partner_model = self.env["res.partner"]
        rows = []
        ranking = sorted(partner_counts.items(), key=lambda item: (-item[1], item[0]))[
            :10
        ]
        for partner_id, count in ranking:
            partner = partner_model.browse(partner_id)
            days = sorted(partner_days.get(partner_id) or [])
            avg_gap = 0.0
            if len(days) > 1:
                avg_gap = round((days[-1] - days[0]).days / (len(days) - 1), 1)
            rows.append(
                {
                    "name": partner.display_name,
                    "district": partner.city or "",
                    "services": count,
                    "months": len({(day.year, day.month) for day in days}),
                    "avg_gap": avg_gap,
                    "returning": partner_id in returning_ids,
                }
            )
        return rows

    def action_print_pdf(self):
        self.ensure_one()
        return self.env.ref(
            "field_operation_pest_analysis.action_report_pest_trend"
        ).report_action(self)
