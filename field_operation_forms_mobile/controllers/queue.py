"""Forms-only mobile queue.

The general mobile API hangs forms off a job (``/jobs/<id>/forms``): the app has
to know which operation it is visiting first. A form-only crew never picks a
job, so this module exposes the same forms as a flat, worker-scoped queue.

Form reading, saving, signing and completing stay in ``field_operation_mobile_api``;
only the entry point lives here, on the same prefix and the same bearer token.
"""

from odoo import fields, http
from odoo.http import request

from odoo.addons.field_operation_mobile_api.controllers.common import (
    API_PREFIX,
    access_error,
    error_response,
    ok_response,
    require_token,
)

FORMS = "field.operation.forms"
MODULE = "field_operation_forms_mobile"
#: What the worker still has to do; ``done`` and ``cancel`` leave his list.
OPEN_STATUSES = ("new", "completed")
DEFAULT_LIMIT = 30
MAX_LIMIT = 100


def _iso(value):
    return fields.Datetime.to_string(value) if value else None


def _split(value):
    return [item.strip() for item in (value or "").split(",") if item.strip()]


def _int(value, default, low, high):
    try:
        return min(max(int(value), low), high)
    except (TypeError, ValueError):
        return default


def _selection_keys(model, field_name):
    selection = model._fields[field_name].selection
    if callable(selection):
        selection = selection(model)
    return [key for key, _label in selection]


def _partner_brief(partner):
    if not partner:
        return None
    return {
        "id": partner.id,
        "name": partner.display_name,
        "phone": partner.phone or "",
        "city": partner.city or "",
    }


def _operation_of(form):
    """The linked operation, but only if the caller may read it.

    An office user can hold the forms rule without the operation rule; the row
    must still come back, just without the job header.
    """
    operation_id = form.sudo().operation_id.id
    if not operation_id:
        return None
    operation = request.env["field.operation"].browse(operation_id)
    return operation if operation.has_access("read") else None


def _brief(form):
    """One queue row: enough to pick a form on a phone, no line data."""
    operation = _operation_of(form)
    return {
        "id": form.id,
        "reference": form.name,
        "subject": form.subject or "",
        "status": form.status,
        "service_type": form.service_type or "",
        "signed": bool(form.signed),
        "customer": _partner_brief(form.customer_id),
        "address": _partner_brief(form.address_id),
        "operation": {
            "id": operation.id,
            "reference": operation.name,
            "subject": operation.subject or "",
            "district": operation.district_id or "",
        }
        if operation
        else None,
        "team": {"id": form.team_id.id, "name": form.team_id.display_name}
        if form.team_id
        else None,
        "start_date": _iso(form.start_date),
        "end_date": _iso(form.end_date),
        "write_date": _iso(form.write_date),
    }


class FieldOperationFormsMobileQueue(http.Controller):
    @http.route(
        API_PREFIX + "/forms",
        type="http",
        auth="none",
        methods=["GET"],
        csrf=False,
        save_session=False,
    )
    @require_token
    def my_forms(self, user, **kwargs):
        """The worker's own form queue.

        ``mine`` (default 1) is the same rule the forms record rule uses: the
        form is mine when I lead the team or I am one of its assigned people.
        An office user who sees everything can pass ``mine=0``.
        """
        denied = access_error(FORMS, "Formlar")
        if denied:
            return denied

        forms_model = request.env[FORMS]
        allowed = _selection_keys(forms_model, "status")

        statuses = _split(kwargs.get("status"))
        if not statuses:
            statuses = list(OPEN_STATUSES)
        unknown = [status for status in statuses if status not in allowed]
        if unknown:
            return error_response(
                "INVALID_STATUS",
                "Bilinmeyen form durumu.",
                details={"unknown": unknown, "allowed": allowed},
            )

        mine = str(kwargs.get("mine", "1")).strip().lower() not in ("0", "false", "no")
        limit = _int(kwargs.get("limit"), DEFAULT_LIMIT, 1, MAX_LIMIT)
        offset = _int(kwargs.get("offset"), 0, 0, 100000)

        domain = []
        if mine:
            domain += [
                "|",
                ("team_leader_id", "=", user.id),
                ("person_ids.user_id", "=", user.id),
            ]
        scoped = domain + [("status", "in", statuses)]
        term = (kwargs.get("q") or "").strip()
        if term:
            scoped += [
                "|",
                "|",
                ("name", "ilike", term),
                ("subject", "ilike", term),
                ("customer_id.name", "ilike", term),
            ]

        total = forms_model.search_count(scoped)
        forms = forms_model.search(
            scoped, limit=limit, offset=offset, order="start_date desc, id desc"
        )
        counts = {
            status: forms_model.search_count(domain + [("status", "=", status)])
            for status in allowed
        }
        return ok_response(
            {
                "forms": [_brief(form) for form in forms],
                "total": total,
                "counts": counts,
                "limit": limit,
                "offset": offset,
                "has_more": offset + len(forms) < total,
            }
        )

    @http.route(
        API_PREFIX + "/meta/forms-queue",
        type="http",
        auth="none",
        methods=["GET"],
        csrf=False,
        save_session=False,
    )
    @require_token
    def forms_queue_meta(self, user, **kwargs):
        """Lets the form-only client check it talks to a server that has the queue."""
        module = request.env["ir.module.module"].sudo().search([("name", "=", MODULE)])
        return ok_response(
            {
                "app": "forms",
                "version": module.latest_version if module else "",
                "features": ["forms_queue"],
                "default_status": list(OPEN_STATUSES),
            }
        )
