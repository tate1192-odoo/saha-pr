# field_operation_report/wizard/field_operation_report_wizard.py

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

CLOSED_STATUSES = ("done",)
OPEN_STATUSES = ("draft", "planned", "progress")


class FieldOperationReportWizard(models.TransientModel):
    _name = "field.operation.report.wizard"
    _description = "Field Operation Team Report"

    # ``default`` must be a callable in Odoo 19: a plain string is taken as
    # the literal field value, so ``default="_default_date_from"`` made the
    # form open with an invalid date. The lambdas below run at create time.
    date_from = fields.Date(
        string="Start Date",
        required=True,
        default=lambda self: fields.Date.context_today(self).replace(day=1),
    )
    date_to = fields.Date(
        string="End Date",
        required=True,
        default=lambda self: fields.Date.context_today(self),
    )
    team_ids = fields.Many2many(
        "field.operation.team",
        string="Teams",
        help="Leave empty to report every team.",
    )
    service_type_ids = fields.Many2many(
        "field.operation.type",
        string="Service Types",
        help="Leave empty to report every service type.",
    )
    operation_count = fields.Integer(
        string="Services in Scope",
        compute="_compute_operation_count",
    )
    multi_currency = fields.Boolean(
        string="Mixed Currencies",
        compute="_compute_multi_currency",
        help="True when the services in scope are priced in more than one "
        "currency: the printed totals are not converted.",
    )

    @api.constrains("date_from", "date_to")
    def _check_date_range(self):
        for wizard in self:
            if (
                wizard.date_from
                and wizard.date_to
                and wizard.date_from > wizard.date_to
            ):
                raise ValidationError(_("Start Date must not be after End Date."))

    @api.depends("date_from", "date_to", "team_ids", "service_type_ids")
    def _compute_operation_count(self):
        operation_model = self.env["field.operation"]
        for wizard in self:
            wizard.operation_count = operation_model.search_count(wizard._get_domain())

    @api.depends("date_from", "date_to", "team_ids", "service_type_ids")
    def _compute_multi_currency(self):
        """Flag services priced in more than one currency.

        The totals are printed in the company currency without conversion, so
        the report says so instead of showing a silently wrong amount.
        """
        operation_model = self.env["field.operation"]
        for wizard in self:
            groups = operation_model._read_group(
                wizard._get_domain(),
                ["currency_id"],
                ["__count"],
            )
            wizard.multi_currency = len([group for group in groups if group[0]]) > 1

    def _get_domain(self):
        """Services of the period, cancelled ones excluded."""
        self.ensure_one()
        domain = [
            ("report_date", ">=", self.date_from),
            ("report_date", "<=", self.date_to),
            ("status", "!=", "cancel"),
        ]
        if self.team_ids:
            domain.append(("team_id", "in", self.team_ids.ids))
        if self.service_type_ids:
            domain.append(("service_type_id", "in", self.service_type_ids.ids))
        return domain

    def _count_by_group(self, domain, groupby, extra_domain):
        """``{group_id or False: count}`` for one aggregate over the period.

        One ``_read_group`` per metric replaces the previous per-team /
        per-type ``search_count`` loop (N+1): the number of queries now
        depends on the metrics, not on how many teams the period contains.
        """
        operation_model = self.env["field.operation"]
        return {
            (group.id if group else False): count
            for group, count in operation_model._read_group(
                domain + extra_domain,
                [groupby],
                ["__count"],
            )
        }

    def _get_report_data(self):
        """Aggregate the services of the period per team and per type."""
        self.ensure_one()
        operation_model = self.env["field.operation"]
        domain = self._get_domain()

        team_counts = {
            "done": self._count_by_group(
                domain, "team_id", [("status", "in", CLOSED_STATUSES)]
            ),
            "open": self._count_by_group(
                domain, "team_id", [("status", "in", OPEN_STATUSES)]
            ),
            "signed": self._count_by_group(domain, "team_id", [("signed", "=", True)]),
            "measured": self._count_by_group(
                domain, "team_id", [("total_work", ">", 0)]
            ),
        }

        team_rows = []
        for team, services, duration_total, amount in operation_model._read_group(
            domain,
            ["team_id"],
            ["__count", "total_work:sum", "service_price:sum"],
        ):
            key = team.id if team else False
            measured = team_counts["measured"].get(key, 0)
            team_rows.append(
                {
                    "team": team.name if team else self.env._("Unassigned"),
                    "services": services,
                    "done": team_counts["done"].get(key, 0),
                    "open": team_counts["open"].get(key, 0),
                    "signed": team_counts["signed"].get(key, 0),
                    "measured": measured,
                    "duration_total": duration_total,
                    "duration_avg": (
                        round(duration_total / measured, 2) if measured else 0.0
                    ),
                    "amount": amount,
                }
            )
        team_rows.sort(key=lambda row: (-row["services"], row["team"]))

        type_measured = self._count_by_group(
            domain, "service_type_id", [("total_work", ">", 0)]
        )
        type_rows = []
        for (
            service_type,
            services,
            duration_total,
            amount,
        ) in operation_model._read_group(
            domain,
            ["service_type_id"],
            ["__count", "total_work:sum", "service_price:sum"],
        ):
            measured = type_measured.get(service_type.id if service_type else False, 0)
            type_rows.append(
                {
                    "service_type": service_type.name
                    if service_type
                    else self.env._("Unspecified"),
                    "services": services,
                    "amount": amount,
                    "duration_avg": (
                        round(duration_total / measured, 2) if measured else 0.0
                    ),
                }
            )
        type_rows.sort(key=lambda row: -row["services"])

        # One translatable sentence instead of the template's fragmented
        # "Printed by X on Y": fragments cannot be reordered into a correct
        # Turkish sentence, and the date is shown in the user's timezone
        # instead of raw UTC.
        printed_at = (
            fields.Datetime.context_timestamp(self, self.create_date)
            if self.create_date
            else False
        )
        printed_line = ""
        if self.create_uid:
            printed_line = _("Printed by %(user)s on %(date)s") % {
                "user": self.create_uid.name,
                "date": printed_at.strftime("%d.%m.%Y %H:%M") if printed_at else "",
            }

        return {
            "teams": team_rows,
            "types": type_rows,
            "printed_line": printed_line,
            "currency": self.env.company.currency_id,
            "totals": {
                "services": sum(row["services"] for row in team_rows),
                "done": sum(row["done"] for row in team_rows),
                "open": sum(row["open"] for row in team_rows),
                "signed": sum(row["signed"] for row in team_rows),
                "measured": sum(row["measured"] for row in team_rows),
                "amount": sum(row["amount"] for row in team_rows),
            },
        }

    def action_print_pdf(self):
        self.ensure_one()
        return self.env.ref(
            "field_operation_report.action_report_field_operation_team"
        ).report_action(self)
