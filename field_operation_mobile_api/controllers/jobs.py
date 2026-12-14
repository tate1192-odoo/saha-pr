from odoo import fields, http
from odoo.http import request
from odoo.tools import html2plaintext

from ..schema import job_line_values, job_save_values, job_schema, shape
from .common import (
    API_PREFIX,
    access_error,
    conflict_error,
    employee_of,
    error_response,
    get_body,
    idempotent,
    ok_response,
    require_token,
)

OPERATION = "field.operation"
STATUSES = ("draft", "planned", "progress", "done", "cancel")
MOBILE_TARGETS = ("progress", "done")
OFFICE_GROUPS = (
    "field_operation.service_group_user",
    "field_operation.service_group_manager",
    "field_operation.service_group_all",
)
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100


def _clean(value):
    """Collapse the whitespace ``_display_address`` leaves behind."""
    return " ".join((value or "").split())


def _iso(value):
    return fields.Datetime.to_string(value) if value else None


def _brief(operation):
    partner = operation.partner_id
    team = operation.team_id
    return {
        "id": operation.id,
        "reference": operation.name,
        "subject": operation.subject or "",
        "status": operation.status or "draft",
        "start": _iso(operation.start_date),
        "end": _iso(operation.end_date),
        # Lets an offline client send X-Expected-Write-Date on its next write.
        "write_date": _iso(operation.write_date),
        "customer": {
            "id": partner.id,
            "name": _clean(partner.display_name),
            # ``mobile`` is gone in 19.0; keep the fallback out of the payload
            # path so a partner without a phone cannot break the list.
            "phone": _clean(partner.phone or getattr(partner, "mobile", "")),
            "address": _clean(partner.contact_address),
        }
        if partner
        else None,
        "team": {"id": team.id, "name": _clean(team.name)} if team else None,
    }


def _detail(operation):
    payload = _brief(operation)
    payload["description"] = html2plaintext(operation.description or "").strip()
    payload["solution"] = html2plaintext(operation.solution or "").strip()
    payload["type"] = operation.service_type_id.name or ""
    payload["service_type"] = operation.service_type_id.type or ""
    payload["signed"] = bool(operation.signed)
    # Schema-driven outcome block: the base whitelist plus whatever the
    # installed service addons contribute for this operation's type.
    schema = job_schema(operation.env, payload["service_type"])
    payload["fields"] = schema
    payload["values"] = shape(operation, schema)
    payload["lines"] = job_line_values(operation, payload["service_type"])
    return payload


def _domain(user):
    """Office users see every job they may read; workers only their own.

    The record rules of ``field_operation`` stay in force: this domain only
    narrows what the API offers, it never widens what the user may read.
    """
    if any(user.has_group(group) for group in OFFICE_GROUPS):
        return []
    employee = employee_of(user)
    if not employee:
        return [("id", "=", 0)]
    return [
        "|",
        "|",
        ("person_ids", "in", employee.ids),
        ("team_leader_id", "=", user.id),
        ("team_head", "=", employee.id),
    ]


class FieldOperationMobileJobs(http.Controller):
    @http.route(
        API_PREFIX + "/jobs",
        type="http",
        auth="none",
        methods=["GET"],
        csrf=False,
        save_session=False,
    )
    @require_token
    def list_jobs(self, user, **kwargs):
        denied = access_error(OPERATION, "İş listesi")
        if denied:
            return denied
        try:
            page = max(int(kwargs.get("page") or 1), 1)
        except (TypeError, ValueError):
            page = 1
        try:
            page_size = int(kwargs.get("page_size") or DEFAULT_PAGE_SIZE)
        except (TypeError, ValueError):
            page_size = DEFAULT_PAGE_SIZE
        page_size = min(max(page_size, 1), MAX_PAGE_SIZE)

        status = (kwargs.get("status") or "").strip()
        if status and status not in STATUSES:
            return error_response(
                "INVALID_STATUS", "Geçersiz durum filtresi.", status=400
            )

        domain = _domain(user)
        if status:
            domain = domain + [("status", "=", status)]

        model = request.env[OPERATION]
        total = model.search_count(domain)
        operations = model.search(
            domain,
            offset=(page - 1) * page_size,
            limit=page_size,
            order="start_date asc, id desc",
        )
        return ok_response(
            {
                "jobs": [_brief(operation) for operation in operations],
                "pagination": {
                    "page": page,
                    "page_size": page_size,
                    "total": total,
                    "has_more": (page - 1) * page_size + len(operations) < total,
                },
            }
        )

    @http.route(
        API_PREFIX + "/jobs/<int:job_id>",
        type="http",
        auth="none",
        methods=["GET"],
        csrf=False,
        save_session=False,
    )
    @require_token
    def job_detail(self, user, job_id, **kwargs):
        denied = access_error(OPERATION, "İş detayı")
        if denied:
            return denied
        operation = request.env[OPERATION].browse(job_id)
        if not operation.exists():
            return error_response("NOT_FOUND", "İş kaydı bulunamadı.", status=404)
        if not operation.has_access("read"):
            return error_response("FORBIDDEN", "Bu işe erişim yok.", status=403)
        return ok_response(_detail(operation))

    @http.route(
        API_PREFIX + "/jobs/<int:job_id>",
        type="http",
        auth="none",
        methods=["POST"],
        csrf=False,
        save_session=False,
    )
    @require_token
    @idempotent
    def job_save(self, user, job_id, **kwargs):
        denied = access_error(OPERATION, "İş kaydı")
        if denied:
            return denied
        body = get_body()
        operation = request.env[OPERATION].browse(job_id)
        if not operation.exists():
            return error_response("NOT_FOUND", "İş kaydı bulunamadı.", status=404)
        if not operation.has_access("read"):
            return error_response("FORBIDDEN", "Bu işe erişim yok.", status=403)
        if operation.status in ("done", "cancel"):
            return error_response(
                "INVALID_TRANSITION",
                "Kapanmış iş mobil uygulamadan değiştirilemez.",
                status=409,
            )
        if not operation.has_access("write"):
            return error_response("FORBIDDEN", "Bu işe erişim yok.", status=403)
        conflict = conflict_error(
            operation, "İş", lambda: _detail(operation), body=body
        )
        if conflict:
            return conflict
        values = job_save_values(operation, body)
        if values:
            operation.write(values)
        return ok_response(_detail(operation))

    @http.route(
        API_PREFIX + "/jobs/<int:job_id>/status",
        type="http",
        auth="none",
        methods=["POST"],
        csrf=False,
        save_session=False,
    )
    @require_token
    @idempotent
    def job_status(self, user, job_id, **kwargs):
        denied = access_error(OPERATION, "İş durumu")
        if denied:
            return denied
        body = get_body()
        target = (body.get("status") or "").strip()
        if target not in MOBILE_TARGETS:
            return error_response(
                "INVALID_STATUS",
                "Mobil uygulama sadece 'progress' ve 'done' gönderebilir.",
                status=400,
            )

        operation = request.env[OPERATION].browse(job_id)
        if not operation.exists():
            return error_response("NOT_FOUND", "İş kaydı bulunamadı.", status=404)
        if not operation.has_access("read"):
            return error_response("FORBIDDEN", "Bu işe erişim yok.", status=403)
        conflict = conflict_error(operation, "İş", lambda: _brief(operation), body=body)
        if conflict:
            return conflict
        # A closed job is history: say so before the write rule turns it into a
        # bare 403, which reads like a permissions bug.
        if operation.status in ("done", "cancel"):
            return error_response(
                "INVALID_TRANSITION",
                "Kapanmış iş mobil uygulamadan değiştirilemez.",
                status=409,
            )
        if not operation.has_access("write"):
            return error_response("FORBIDDEN", "Bu işe erişim yok.", status=403)
        if operation.status == target:
            return ok_response(_brief(operation))

        if target == "progress":
            operation.action_progress()
        else:
            operation.action_done()
        return ok_response(_brief(operation))
