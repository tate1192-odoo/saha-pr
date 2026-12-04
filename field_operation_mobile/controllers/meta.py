from odoo import http
from odoo.http import request

from .common import API_PREFIX, ok_response, require_token

#: Fields the mobile app may render. A field missing here never leaves the
#: server; a field the user's groups hide never appears either (``fields_get``
#: filters on the user's own groups). The two lists are therefore the outer
#: limit and the customer's group setup is the inner one.
JOB_FIELDS = [
    "name",
    "subject",
    "status",
    "start_date",
    "end_date",
    "partner_id",
    "person_ids",
    "team_id",
    "description",
    "solution",
    "signed",
    "service_price",
    "total_work",
]

FORM_FIELDS = [
    "name",
    "subject",
    "status",
    "start_date",
    "end_date",
    "customer_id",
    "operation_id",
    "person_ids",
    "description",
    "solution",
    "signed",
    "customer_signed_by",
    "signed_on",
    "staff_signed_by",
]

#: Extra form fields per service type, contributed by the extension modules.
TYPE_FIELDS = {
    "pest": [
        "hygiene",
        "infestation",
        "insulation",
        "storage",
        "efk_ift",
        "monitors",
        "others",
        "residence",
        "place",
        "application_method",
        "application_place",
        "security_precautions",
        "pest_type_ids",
        "responsible_manager_id",
    ],
    "disinfect": [
        "before_ph",
        "after_ph",
        "before_cl",
        "after_cl",
    ],
    "grease_duct": [
        "grease_duct_no",
        "grease_access_status",
        "grease_access_note",
        "grease_next_cleaning_date",
        "grease_total_length",
    ],
}

#: One2many line model per service type: the field on the form, the model and
#: the columns the app may show and write.
TYPE_LINES = {
    "pest": {
        "field": "pesticide_ids",
        "model": "field.operation.forms.pest",
        "fields": ["product_id", "product_qty", "used_equipment"],
    },
    "disinfect": {
        "field": "disinfect_ids",
        "model": "field.operation.forms.disinfect",
        "fields": [
            "product_id",
            "tank_dimensions",
            "cleaning",
            "disinfection",
            "ozone",
            "filter_change",
        ],
    },
    "grease_duct": {
        "field": "grease_duct_ids",
        "model": "field.operation.forms.grease_duct",
        "fields": ["duct_type", "quantity", "length", "note"],
    },
}

#: Never written through the generic save endpoint: the status has its own
#: transitions, the reference and the job link belong to the office.
SYSTEM_FIELDS = {"status", "name", "signed", "operation_id"}

#: Models the app may search by name (combo boxes in a form line). Anything
#: else stays unsearchable, so the endpoint cannot be used to enumerate users,
#: partners or other records.
LOOKUP_MODELS = {
    "product.product": "name",
    "field.disinfect.product": "name",
    "field.operation.pest.type": "name",
}

SIGNATURE_FIELDS = {
    "customer": ("customer_signature", "customer_signed_by"),
    "staff": ("staff_signature", "staff_signed_by"),
}


def field_schema(model, names):
    """Definitions of ``names`` the current user is allowed to read."""
    available = request.env[model].fields_get(names)
    schema = []
    for name in names:
        spec = available.get(name)
        if not spec:
            continue
        schema.append(
            {
                "name": name,
                "label": spec.get("string") or name,
                "type": spec.get("type"),
                "required": bool(spec.get("required")),
                "readonly": bool(spec.get("readonly")),
                "relation": spec.get("relation") or None,
                "selection": [
                    {"value": value, "label": label}
                    for value, label in (spec.get("selection") or [])
                ],
            }
        )
    return schema


def service_type_of(form):
    return form.service_type_id.type or ""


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
        return ok_response({"fields": field_schema("field.operation", JOB_FIELDS)})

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
