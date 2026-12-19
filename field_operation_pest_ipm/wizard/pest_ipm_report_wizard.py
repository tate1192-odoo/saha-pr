# field_operation_pest_ipm/wizard/pest_ipm_report_wizard.py

from collections import defaultdict
from datetime import date

from dateutil.relativedelta import relativedelta

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.tools.misc import format_date, format_datetime, formatLang

GROUP_BY_SELECTION = [
    ("month", "Month"),
    ("quarter", "Quarter"),
    ("year", "Year"),
]

#: Columns the landscape table can hold without running over the page edge.
MAX_PERIOD_COLUMNS = 12

#: Height in pixels of the trend chart plot area (matches .ipm-chart-track).
CHART_HEIGHT_PX = 62

#: Sites listed in the problem areas table before it is truncated.
PROBLEM_AREA_LIMIT = 10

#: CAPA rows printed in the report before the list is truncated.
CAPA_REPORT_LIMIT = 30


class FieldOperationPestIpmReportWizard(models.TransientModel):
    """Filters and aggregation of the IPM trend report.

    The wizard reads the IPM detections of the selected period; the analysis
    screens and the printed report share the same domain and grouping rules.
    The report is laid out per customer and location, with the pest type
    distribution rolled up through the parent/subtype hierarchy.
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
    partner_ids = fields.Many2many(
        "res.partner",
        string="Customers",
        help="Leave empty to report every customer.",
    )
    site_ids = fields.Many2many(
        "field.operation.pest.site",
        string="Sites",
        help="Leave empty to report every site.",
    )
    pest_type_ids = fields.Many2many(
        "field.operation.pest.type",
        string="Pest Types",
        help="Leave empty to report every pest type. Selecting a parent pest "
        "type includes its subtypes.",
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

    @api.constrains("date_from", "date_to", "group_by")
    def _check_period(self):
        for wizard in self:
            if not (wizard.date_from and wizard.date_to):
                continue
            if wizard.date_from > wizard.date_to:
                raise ValidationError(
                    _("The end date cannot be before the start date.")
                )
            period_count = len(wizard._period_keys())
            if period_count > MAX_PERIOD_COLUMNS:
                raise ValidationError(
                    _(
                        "The selected range produces %(count)s period columns;"
                        " the report table fits at most %(max)s. Choose a"
                        " shorter range or a coarser grouping.",
                        count=period_count,
                        max=MAX_PERIOD_COLUMNS,
                    )
                )

    def _get_domain(self):
        """IPM detections of the selected period and filters."""
        self.ensure_one()
        domain = [
            ("detection_date", ">=", self.date_from),
            ("detection_date", "<=", self.date_to),
        ]
        if self.partner_ids:
            domain.append(("partner_id", "in", self.partner_ids.ids))
        if self.site_ids:
            domain.append(("site_id", "in", self.site_ids.ids))
        if self.pest_type_ids:
            domain.append(("pest_type_id", "child_of", self.pest_type_ids.ids))
        return domain

    @api.depends("date_from", "date_to", "partner_ids", "site_ids", "pest_type_ids")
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
        # Month columns show only the month name: the period range in the
        # header already carries the year, and <=12 consecutive months never
        # repeat a month name.
        year, month = key.split("-")
        return format_date(self.env, date(int(year), int(month), 1), date_format="MMM")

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

    def _get_location_rows(self, domain, granularity, keys):
        """Pest counts per period grouped into customer and location rows.

        Each customer gets a bold subtotal row followed by its location rows;
        quiet periods stay zero so a row always covers every period column.
        """
        detection_model = self.env["field.operation.pest.detection"]
        key_set = set(keys)
        counts = defaultdict(lambda: defaultdict(int))
        detections = defaultdict(int)
        for (
            partner,
            site,
            bucket,
            pest_count,
            detection_count,
        ) in detection_model._read_group(
            domain,
            ["partner_id", "site_id", granularity],
            ["count:sum", "__count"],
        ):
            key = self._period_key(bucket)
            if key not in key_set or not partner or not site:
                continue
            pair = (partner.id, site.id)
            counts[pair][key] += pest_count or 0
            detections[pair] += detection_count

        exceedances = defaultdict(int)
        exceedance_domain = domain + [("is_over_threshold", "=", True)]
        for partner, site, bucket, detection_count in detection_model._read_group(
            exceedance_domain,
            ["partner_id", "site_id", granularity],
            ["__count"],
        ):
            key = self._period_key(bucket)
            if key in key_set and partner and site:
                exceedances[(partner.id, site.id)] += detection_count

        stations = defaultdict(set)
        for site, station, _count in detection_model._read_group(
            domain, ["site_id", "station_id"], ["__count"]
        ):
            if site and station:
                stations[site.id].add(station.id)

        site_model = self.env["field.operation.pest.site"]
        partner_model = self.env["res.partner"]
        sites = site_model.browse({site_id for _partner_id, site_id in counts})
        partners = partner_model.browse({partner_id for partner_id, _site_id in counts})
        rows = []
        for partner in partners.sorted(key=lambda p: (p.name or "", p.id)):
            partner_sites = sites.filtered(
                lambda site, partner=partner: site.partner_id.id == partner.id
            ).sorted(key=lambda s: (s.name or "", s.id))
            if not partner_sites:
                continue
            partner_counts = {key: 0 for key in keys}
            partner_row = {
                "kind": "customer",
                "name": partner.name or "",
                "counts": partner_counts,
                "total": 0,
                "detections": 0,
                "exceedances": 0,
                "stations": 0,
            }
            site_rows = []
            partner_station_ids = set()
            for site in partner_sites:
                pair = (partner.id, site.id)
                site_counts = {key: counts[pair][key] for key in keys}
                site_total = sum(site_counts.values())
                site_stations = stations.get(site.id, set())
                row = {
                    "kind": "site",
                    "name": site.name or "",
                    "counts": site_counts,
                    "total": site_total,
                    "detections": detections[pair],
                    "exceedances": exceedances[pair],
                    "stations": len(site_stations),
                }
                site_rows.append(row)
                for key in keys:
                    partner_counts[key] += site_counts[key]
                partner_row["total"] += site_total
                partner_row["detections"] += row["detections"]
                partner_row["exceedances"] += row["exceedances"]
                partner_station_ids |= site_stations
            partner_row["stations"] = len(partner_station_ids)
            rows.append(partner_row)
            rows.extend(site_rows)
        return rows

    def _get_type_breakdown(self, domain):
        """Pest count per pest type, with subtypes rolled up under their parent."""
        detection_model = self.env["field.operation.pest.detection"]
        pest_type_model = self.env["field.operation.pest.type"]
        totals = defaultdict(int)
        detections = defaultdict(int)
        for pest_type, pest_count, detection_count in detection_model._read_group(
            domain, ["pest_type_id"], ["count:sum", "__count"]
        ):
            if pest_type:
                totals[pest_type.id] += pest_count or 0
                detections[pest_type.id] += detection_count

        detected_types = pest_type_model.browse(list(totals))
        parent_ids = set(detected_types.filtered("parent_id").mapped("parent_id").ids)
        all_types = pest_type_model.browse(set(totals) | parent_ids)
        typed_total = sum(totals.values())

        def _share(amount):
            return round(100.0 * amount / typed_total, 1) if typed_total else 0.0

        def _share_display(amount):
            return formatLang(self.env, _share(amount), digits=1)

        rows = []
        roots = all_types.filtered(lambda pest_type: not pest_type.parent_id)
        root_totals = {}
        root_detections = {}
        for root in roots:
            children = root.child_ids.filtered(lambda child: child.id in totals)
            root_totals[root.id] = totals.get(root.id, 0) + sum(
                totals[child.id] for child in children
            )
            root_detections[root.id] = detections.get(root.id, 0) + sum(
                detections[child.id] for child in children
            )
        for root in roots.sorted(key=lambda pt: (-root_totals[pt.id], pt.name or "")):
            rows.append(
                {
                    "name": root.name,
                    "level": 0,
                    "total": root_totals[root.id],
                    "detections": root_detections[root.id],
                    "share": _share(root_totals[root.id]),
                    "share_text": _share_display(root_totals[root.id]),
                }
            )
            children = root.child_ids.filtered(lambda child: child.id in totals)
            for child in children.sorted(key=lambda c: (-totals[c.id], c.name or "")):
                rows.append(
                    {
                        "name": child.name,
                        "level": 1,
                        "total": totals[child.id],
                        "detections": detections[child.id],
                        "share": _share(totals[child.id]),
                        "share_text": _share_display(totals[child.id]),
                    }
                )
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
                "date": format_date(self.env, detection.detection_date),
                "customer": detection.partner_id.name,
                "site": detection.site_id.name,
                "station": detection.station_id.name,
                "pest_type": detection.pest_type_id.display_name,
                "count": detection.count,
                "threshold": detection.activity_threshold,
            }
            for detection in detections
        ]

    def _get_exceedance_periods(self, domain, granularity, keys):
        """Over-threshold detection count of every period; empty stays zero."""
        counts = {key: 0 for key in keys}
        for bucket, detection_count in self.env[
            "field.operation.pest.detection"
        ]._read_group(
            domain + [("is_over_threshold", "=", True)],
            [granularity],
            ["__count"],
        ):
            key = self._period_key(bucket)
            if key in counts:
                counts[key] = detection_count
        return counts

    def _get_chart_rows(self, periods, period_counts, period_exceedances):
        """Bar per period for the trend chart; height is relative to the peak."""
        max_count = max(period_counts.values()) if period_counts else 0
        rows = []
        for period in periods:
            key = period["key"]
            count = period_counts.get(key, 0)
            height = (
                max(2, int(round(CHART_HEIGHT_PX * count / max_count)))
                if max_count and count
                else 0
            )
            rows.append(
                {
                    "label": period["label"],
                    "count": count,
                    "exceedances": period_exceedances.get(key, 0),
                    "height": height,
                    "offset": CHART_HEIGHT_PX - height,
                    "over": bool(period_exceedances.get(key, 0)),
                }
            )
        return rows, max_count

    def _get_catch_analysis(self, domain):
        """Catch (pest count) per station type with share and average."""
        detection_model = self.env["field.operation.pest.detection"]
        station_model = self.env["field.operation.pest.station"]
        station_totals = {}
        for station, pest_count, detection_count in detection_model._read_group(
            domain, ["station_id"], ["count:sum", "__count"]
        ):
            if station:
                station_totals[station.id] = (pest_count or 0, detection_count)
        type_labels = dict(
            station_model._fields["station_type"]._description_selection(self.env)
        )
        buckets = defaultdict(lambda: {"stations": 0, "detections": 0, "count": 0})
        for station in station_model.browse(list(station_totals)):
            bucket = buckets[station.station_type or "other"]
            pest_count, detection_count = station_totals[station.id]
            bucket["stations"] += 1
            bucket["detections"] += detection_count
            bucket["count"] += pest_count
        total_count = sum(bucket["count"] for bucket in buckets.values())
        total_stations = sum(bucket["stations"] for bucket in buckets.values())
        total_detections = sum(
            bucket["detections"] for bucket in buckets.values()
        )

        def _share(amount):
            return round(100.0 * amount / total_count, 1) if total_count else 0.0

        def _row(label, stations, detections, count):
            return {
                "type": label,
                "stations": stations,
                "detections": detections,
                "count": count,
                "share": _share(count),
                "share_text": formatLang(self.env, _share(count), digits=1),
                "average_text": formatLang(
                    self.env, count / stations if stations else 0.0, digits=1
                ),
            }

        rows = [
            _row(
                type_labels.get(key, key),
                bucket["stations"],
                bucket["detections"],
                bucket["count"],
            )
            for key, bucket in sorted(
                buckets.items(), key=lambda item: (-item[1]["count"], item[0])
            )
        ]
        totals = _row(
            "Total", total_stations, total_detections, total_count
        )
        return {"rows": rows, "totals": totals}

    def _get_problem_areas(self, domain):
        """Sites with detections above threshold, ranked by severity."""
        detection_model = self.env["field.operation.pest.detection"]
        severity_labels = dict(
            detection_model._fields["severity"]._description_selection(self.env)
        )
        severity_rank = {"low": 1, "medium": 2, "high": 3}
        buckets = {}
        exceedances = detection_model.search(
            domain + [("is_over_threshold", "=", True)]
        )
        for detection in exceedances:
            site = detection.site_id
            if not site:
                continue
            bucket = buckets.setdefault(
                site.id,
                {
                    "site": site,
                    "stations": set(),
                    "exceedances": 0,
                    "severity": "low",
                    "worst_count": 0,
                    "worst_threshold": 0,
                    "worst_excess": 0,
                    "worst_ratio": 0.0,
                },
            )
            bucket["stations"].add(detection.station_id.id)
            bucket["exceedances"] += 1
            if severity_rank.get(detection.severity, 0) > severity_rank.get(
                bucket["severity"], 0
            ):
                bucket["severity"] = detection.severity
            excess = detection.count - detection.activity_threshold
            ratio = (
                detection.count / detection.activity_threshold
                if detection.activity_threshold
                else float(detection.count)
            )
            if (excess, ratio) > (bucket["worst_excess"], bucket["worst_ratio"]):
                bucket["worst_excess"] = excess
                bucket["worst_ratio"] = ratio
                bucket["worst_count"] = detection.count
                bucket["worst_threshold"] = detection.activity_threshold
        site_counts = {}
        for site, pest_count in detection_model._read_group(
            domain, ["site_id"], ["count:sum"]
        ):
            if site:
                site_counts[site.id] = pest_count or 0
        rows = []
        for site_id, bucket in buckets.items():
            site = bucket["site"]
            worst_text = (
                f"{bucket['worst_count']} / {bucket['worst_threshold']}"
            )
            rows.append(
                {
                    "customer": site.partner_id.name or "",
                    "site": site.name or "",
                    "stations": len(bucket["stations"]),
                    "exceedances": bucket["exceedances"],
                    "severity": bucket["severity"],
                    "severity_label": severity_labels.get(
                        bucket["severity"], bucket["severity"]
                    ),
                    "worst_text": worst_text,
                    "total": site_counts.get(site_id, 0),
                }
            )
        rows.sort(
            key=lambda row: (
                -severity_rank.get(row["severity"], 0),
                -row["exceedances"],
                -row["total"],
                row["site"],
            )
        )
        note = ""
        total_sites = len(rows)
        if total_sites > PROBLEM_AREA_LIMIT:
            rows = rows[:PROBLEM_AREA_LIMIT]
            note = _(
                "Showing the top %(shown)s of %(total)s sites with detections"
                " above their station threshold.",
                shown=len(rows),
                total=total_sites,
            )
        return rows, note

    def _get_capas(self):
        """CAPA actions overlapping the period (open or closed within it).

        The summary covers every action in scope; the table shows the latest
        CAPA_REPORT_LIMIT rows and a note states how many were left out.
        """
        capa_model = self.env["field.operation.pest.capa"]
        domain = [
            ("date_open", "<=", self.date_to),
            "|",
            ("date_closed", "=", False),
            ("date_closed", ">=", self.date_from),
        ]
        if self.partner_ids:
            domain.append(("partner_id", "in", self.partner_ids.ids))
        if self.site_ids:
            domain.append(("site_id", "in", self.site_ids.ids))
        total = capa_model.search_count(domain)
        capas = capa_model.search(
            domain, order="date_open desc, id desc", limit=CAPA_REPORT_LIMIT
        )
        type_labels = dict(
            capa_model._fields["action_type"]._description_selection(self.env)
        )
        state_labels = dict(
            capa_model._fields["state"]._description_selection(self.env)
        )
        eff_labels = dict(
            capa_model._fields["effectiveness"]._description_selection(self.env)
        )

        def _display_date(value):
            return format_date(self.env, value) if value else ""

        rows = []
        state_counts = defaultdict(int)
        eff_counts = defaultdict(int)
        if total:
            for state, count in capa_model._read_group(
                domain, ["state"], ["__count"]
            ):
                if state:
                    state_counts[state] = count
            for effectiveness, count in capa_model._read_group(
                domain, ["effectiveness"], ["__count"]
            ):
                if effectiveness:
                    eff_counts[effectiveness] = count
        overdue = (
            capa_model.search_count(domain + [("is_overdue", "=", True)])
            if total
            else 0
        )
        for capa in capas:
            verification = ""
            if capa.verification_date:
                parts = [format_date(self.env, capa.verification_date)]
                if capa.verified_by:
                    parts.append(capa.verified_by.name)
                verification = " · ".join(part for part in parts if part)
            rows.append(
                {
                    "name": capa.name,
                    "customer": capa.partner_id.name or "",
                    "site": capa.site_id.name or "",
                    "type": type_labels.get(capa.action_type, capa.action_type),
                    "problem": capa.problem,
                    "root_cause": capa.root_cause or "",
                    "action_plan": capa.action_plan,
                    "responsible": capa.responsible_id.name or "",
                    "date_open": _display_date(capa.date_open),
                    "date_deadline": _display_date(capa.date_deadline),
                    "date_closed": _display_date(capa.date_closed),
                    "state": state_labels.get(capa.state, capa.state),
                    "effectiveness": eff_labels.get(
                        capa.effectiveness, capa.effectiveness
                    ),
                    "verification": verification,
                    "verification_note": capa.verification_note or "",
                    "is_overdue": capa.is_overdue,
                }
            )
        summary = {
            "total": total,
            "open": state_counts.get("open", 0),
            "in_progress": state_counts.get("in_progress", 0),
            "done": state_counts.get("done", 0),
            "verified": state_counts.get("verified", 0),
            "cancelled": state_counts.get("cancelled", 0),
            "effective": eff_counts.get("effective", 0),
            "not_effective": eff_counts.get("not_effective", 0),
            "pending": eff_counts.get("pending", 0),
            "overdue": overdue,
        }
        summary_text = _(
            "Actions in scope: %(total)s · Open: %(open)s · In Progress:"
            " %(in_progress)s · Done: %(done)s · Verified: %(verified)s ·"
            " Cancelled: %(cancelled)s · Effective: %(effective)s · Not"
            " Effective: %(not_effective)s · Pending verification:"
            " %(pending)s · Overdue: %(overdue)s",
            **summary,
        )
        note = ""
        if total > len(rows):
            note = _(
                "Showing the latest %(shown)s of %(total)s CAPA actions in"
                " scope.",
                shown=len(rows),
                total=total,
            )
        return rows, summary, summary_text, note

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
        location_rows = self._get_location_rows(domain, granularity, keys)
        type_rows, typed_total = self._get_type_breakdown(domain)
        exceedance_domain = domain + [("is_over_threshold", "=", True)]
        exceedance_total = detection_model.search_count(exceedance_domain)
        exceedances = self._get_exceedances(domain)
        periods = [
            {"key": key, "label": self._period_label(key)} for key in keys
        ]
        period_exceedances = self._get_exceedance_periods(
            domain, granularity, keys
        )
        chart_rows, chart_max = self._get_chart_rows(
            periods, period_counts, period_exceedances
        )
        catch = self._get_catch_analysis(domain)
        problem_areas, problem_area_note = self._get_problem_areas(domain)
        capas, capa_summary, capa_summary_text, capa_note = self._get_capas()
        exceedance_note = ""
        if exceedance_total > len(exceedances):
            exceedance_note = _(
                "Showing the latest %(shown)s of %(total)s detections above "
                "their station threshold.",
                shown=len(exceedances),
                total=exceedance_total,
            )
        return {
            "periods": periods,
            "chart": chart_rows,
            "chart_max": chart_max,
            "chart_note": _(
                "Bar height = total pest count per period; bars marked *"
                " (amber) show periods with detections above their station"
                " threshold (peak: %(peak)s).",
                peak=chart_max,
            ),
            "catch": catch,
            "problem_areas": problem_areas,
            "problem_area_note": problem_area_note,
            "capas": capas,
            "capa_summary": capa_summary,
            "capa_summary_text": capa_summary_text,
            "capa_note": capa_note,
            "locations": location_rows,
            "types": type_rows,
            "totals": {
                "count": sum(period_counts.values()),
                "detections": sum(period_detections.values()),
                "typed": typed_total,
                "exceedances": exceedance_total,
                "stations": len(
                    detection_model._read_group(domain, ["station_id"], ["__count"])
                ),
                "sites": len(
                    detection_model._read_group(domain, ["site_id"], ["__count"])
                ),
                "customers": len(
                    detection_model._read_group(domain, ["partner_id"], ["__count"])
                ),
            },
            "exceedance_note": exceedance_note,
            "exceedances": exceedances,
            "printed_by": self.create_uid.name,
            "printed_on": format_datetime(self.env, self.create_date),
            "scope": {
                "customers": ", ".join(self.partner_ids.mapped("name"))
                or _("All customers"),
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
