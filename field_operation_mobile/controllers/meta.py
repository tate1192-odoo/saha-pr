from odoo import http
from odoo.http import request

from ..schema import (
    FORM_FIELDS,
    JOB_FIELDS,
    LOOKUP_MODELS,
    SIGNATURE_FIELDS,
    SYSTEM_FIELDS,
    TYPE_FIELDS,
    TYPE_LINES,
    job_field_names,
    job_lines,
    service_type_of,
)
from ..schema import field_schema as _field_schema
from .common import API_PREFIX, ok_response, require_token

# Re-exported for the forms controller and the tests that imported them here.
__all__ = [
    "FORM_FIELDS",
    "JOB_FIELDS",
    "LOOKUP_MODELS",
    "SIGNATURE_FIELDS",
    "SYSTEM_FIELDS",
    "TYPE_FIELDS",
    "TYPE_LINES",
    "field_schema",
    "service_type_of",
]


def field_schema(model, names):
    return _field_schema(request.env, model, names)


class FieldOperationMobileMeta(http.Controller):
    @http.route(
        API_PREFIX + "/meta/lookup",
        type="http",
        auth="none",
        methods=["GET"],
        csrf=False,
        save_session=False,
    )
    @require_token
    def lookup(self, user, **kwargs):
        """Name search for the whitelisted models only."""
        model = (kwargs.get("model") or "").strip()
        if model not in LOOKUP_MODELS or model not in request.env:
            # Not whitelisted, or the addon behind it is not installed here.
            return ok_response({"records": []})
        term = (kwargs.get("q") or "").strip()
        try:
            limit = min(max(int(kwargs.get("limit") or 20), 1), 50)
        except (TypeError, ValueError):
            limit = 20
        domain = [("name", "ilike", term)] if term else []
        records = request.env[model].search(domain, limit=limit)
        return ok_response(
            {
                "records": [
                    {"id": record.id, "name": record.display_name} for record in records
                ]
            }
        )

    @http.route(
        API_PREFIX + "/meta/jobs",
        type="http",
        auth="none",
        methods=["GET"],
        csrf=False,
        save_session=False,
    )
    @require_token
    def job_meta(self, user, **kwargs):
        """Job schema; ``?type=<service code>`` adds that addon's block."""
        service_type = (kwargs.get("type") or "").strip()
        if service_type:
            return ok_response(
                {
                    "service_type": service_type,
                    "fields": field_schema(
                        "field.operation", job_field_names(service_type)
                    ),
                    "lines": job_lines(request.env, service_type),
                }
            )
        return ok_response(
            {
                "fields": field_schema("field.operation", JOB_FIELDS),
                "lines": [],
            }
        )

    @http.route(
        API_PREFIX + "/meta/forms",
        type="http",
        auth="none",
        methods=["GET"],
        csrf=False,
        save_session=False,
    )
    @require_token
    def form_meta(self, user, **kwargs):
        service_type = (kwargs.get("type") or "").strip()
        names = FORM_FIELDS + TYPE_FIELDS.get(service_type, [])
        lines = TYPE_LINES.get(service_type)
        payload = {
            "service_type": service_type,
            "fields": field_schema("field.operation.forms", names),
            "lines": None,
        }
        if lines:
            payload["lines"] = {
                "field": lines["field"],
                "fields": field_schema(lines["model"], lines["fields"]),
            }
        return ok_response(payload)

    @http.route(
        API_PREFIX + "/meta/service-types",
        type="http",
        auth="none",
        methods=["GET"],
        csrf=False,
        save_session=False,
    )
    @require_token
    def service_types(self, user, **kwargs):
        """Which form extensions this database actually has installed."""
        available = [
            service_type
            for service_type, spec in TYPE_LINES.items()
            if spec["model"] in request.env
        ]
        return ok_response({"service_types": available})
