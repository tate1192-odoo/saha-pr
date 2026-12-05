import base64
import binascii

from odoo import fields, http
from odoo.exceptions import AccessError
from odoo.http import request

from .common import (
    API_PREFIX,
    access_error,
    conflict_error,
    error_response,
    get_body,
    idempotent,
    ok_response,
    require_token,
)
from .meta import (
    FORM_FIELDS,
    SIGNATURE_FIELDS,
    SYSTEM_FIELDS,
    TYPE_FIELDS,
    TYPE_LINES,
    field_schema,
    service_type_of,
)

FORMS = "field.operation.forms"
MAX_SIGNATURE_BYTES = 2 * 1024 * 1024


def _iso(value):
    return fields.Datetime.to_string(value) if value else None


def _shape(record, schema):
    """Read ``schema`` off ``record`` and wrap relational values as id/name."""
    names = [spec["name"] for spec in schema]
    if not names:
        return {}
    raw = record.read(names)[0]
    values = {}
    for spec in schema:
        value = raw.get(spec["name"])
        if spec["type"] == "many2one" and isinstance(value, (list, tuple)):
            values[spec["name"]] = {"id": value[0], "name": value[1]} if value else None
        elif spec["type"] == "many2many" and isinstance(value, list):
            # ``read`` returns bare ids for m2m; resolving names needs a read on
            # the comodel, which a field worker may not have (hr.employee is the
            # usual case). Names only, through sudo.
            links = record[spec["name"]].sudo()
            values[spec["name"]] = [
                {"id": link.id, "name": link.display_name} for link in links
            ]
        else:
            values[spec["name"]] = value
    return values


def _writable(schema):
    return [
        spec["name"]
        for spec in schema
        if not spec["readonly"] and spec["name"] not in SYSTEM_FIELDS
    ]


def schema_type(schema, name):
    for spec in schema:
        if spec["name"] == name:
            return spec["type"]
    return None


def lines_spec_for(service_type):
    """The line spec only when its addon is installed in this database.

    A database can serve a ``pest`` service type without the
    ``field_operation_forms_pest`` addon (the customer never installed it); the
    form then has no line block at all instead of a KeyError.
    """
    spec = TYPE_LINES.get(service_type)
    if not spec or spec["model"] not in request.env:
        return None
    return spec


def _line_values(form, lines_spec):
    schema = field_schema(lines_spec["model"], lines_spec["fields"])
    lines = form[lines_spec["field"]]
    return {
        "field": lines_spec["field"],
        "fields": schema,
        "records": [_shape(line, schema) for line in lines],
    }


def _form_payload(form):
    service_type = service_type_of(form)
    schema = field_schema(FORMS, FORM_FIELDS + TYPE_FIELDS.get(service_type, []))
    payload = {
        "id": form.id,
        "reference": form.name,
        "status": form.status,
        "service_type": service_type,
        "signed": bool(form.signed),
        "customer_signed": bool(form.customer_signature),
        "staff_signed": bool(form.staff_signature),
        "fields": schema,
        "values": _shape(form, schema),
        "lines": None,
        # Lets an offline client send X-Expected-Write-Date on its next write.
        "write_date": _iso(form.write_date),
    }
    lines_spec = lines_spec_for(service_type)
    if lines_spec:
        payload["lines"] = _line_values(form, lines_spec)
    return payload


def _save_values(form, body):
    """Translate the client payload into an ORM write dict.

    Kept out of the controller so the write path stays readable and the
    whitelist/line handling can be reviewed on its own.
    """
    service_type = service_type_of(form)
    schema = field_schema(FORMS, FORM_FIELDS + TYPE_FIELDS.get(service_type, []))
    allowed = set(_writable(schema))
    values = {}
    for name, value in (body.get("values") or {}).items():
        if name not in allowed:
            continue
        if isinstance(value, dict) and "id" in value:
            values[name] = value["id"]
        elif isinstance(value, list) and schema_type(schema, name) == "many2many":
            ids = [item["id"] if isinstance(item, dict) else item for item in value]
            values[name] = [(6, 0, ids)]
        else:
            values[name] = value

    lines_spec = lines_spec_for(service_type)
    if lines_spec and isinstance(body.get("lines"), list):
        line_schema = field_schema(lines_spec["model"], lines_spec["fields"])
        line_allowed = set(_writable(line_schema))
        commands = [(5, 0, 0)]
        for item in body["lines"]:
            if not isinstance(item, dict):
                continue
            line_values = {}
            for name, value in item.items():
                if name not in line_allowed:
                    continue
                line_values[name] = value["id"] if isinstance(value, dict) else value
            if line_values:
                commands.append((0, 0, line_values))
        values[lines_spec["field"]] = commands
    return values


class FieldOperationMobileForms(http.Controller):
    @http.route(
        API_PREFIX + "/jobs/<int:job_id>/forms",
        type="http",
        auth="none",
        methods=["GET"],
        csrf=False,
        save_session=False,
    )
    @require_token
    def job_forms(self, user, job_id, **kwargs):
        denied = access_error("field.operation", "İşin formları")
        if denied:
            return denied
        job = request.env["field.operation"].browse(job_id)
        if not job.exists() or not job.has_access("read"):
            return error_response("NOT_FOUND", "İş kaydı bulunamadı.", status=404)
        forms = request.env[FORMS].search([("operation_id", "=", job.id)])
        return ok_response(
            {
                "forms": [
                    {
                        "id": form.id,
                        "reference": form.name,
                        "status": form.status,
                        "service_type": service_type_of(form),
                        "signed": bool(form.signed),
                        "write_date": _iso(form.write_date),
                    }
                    for form in forms
                ]
            }
        )

    @http.route(
        API_PREFIX + "/forms/<int:form_id>",
        type="http",
        auth="none",
        methods=["GET"],
        csrf=False,
        save_session=False,
    )
    @require_token
    def form_detail(self, user, form_id, **kwargs):
        denied = access_error("field.operation.forms", "Form")
        if denied:
            return denied
        form = request.env[FORMS].browse(form_id)
        if not form.exists() or not form.has_access("read"):
            return error_response("NOT_FOUND", "Form bulunamadı.", status=404)
        return ok_response(_form_payload(form))

    @http.route(
        API_PREFIX + "/forms/<int:form_id>",
        type="http",
        auth="none",
        methods=["POST"],
        csrf=False,
        save_session=False,
    )
    @require_token
    @idempotent
    def form_save(self, user, form_id, **kwargs):
        denied = access_error("field.operation.forms", "Form kaydı")
        if denied:
            return denied
        body = get_body()
        form = request.env[FORMS].browse(form_id)
        if not form.exists() or not form.has_access("read"):
            return error_response("NOT_FOUND", "Form bulunamadı.", status=404)
        if form.status not in ("new", "completed"):
            return error_response(
                "FORM_CLOSED", "Kapanmış form değiştirilemez.", status=409
            )
        if not form.has_access("write"):
            return error_response("FORBIDDEN", "Bu forma erişim yok.", status=403)
        conflict = conflict_error(form, "Form", lambda: _form_payload(form), body=body)
        if conflict:
            return conflict

        values = _save_values(form, body)
        if values:
            form.write(values)
        return ok_response(_form_payload(form))

    @http.route(
        API_PREFIX + "/forms/<int:form_id>/signature",
        type="http",
        auth="none",
        methods=["POST"],
        csrf=False,
        save_session=False,
    )
    @require_token
    @idempotent
    def form_signature(self, user, form_id, **kwargs):
        denied = access_error("field.operation.forms", "Form imzası")
        if denied:
            return denied
        body = get_body()
        form = request.env[FORMS].browse(form_id)
        if not form.exists() or not form.has_access("read"):
            return error_response("NOT_FOUND", "Form bulunamadı.", status=404)
        if form.status not in ("new", "completed"):
            return error_response(
                "FORM_CLOSED", "Kapanmış form imzalanamaz.", status=409
            )
        if not form.has_access("write"):
            return error_response("FORBIDDEN", "Bu forma erişim yok.", status=403)
        conflict = conflict_error(form, "Form", lambda: _form_payload(form), body=body)
        if conflict:
            return conflict

        kind = (body.get("kind") or "").strip()
        if kind not in SIGNATURE_FIELDS:
            return error_response(
                "INVALID_KIND", "'kind' customer veya staff olmalı.", status=400
            )
        image = body.get("image") or ""
        # The portal posts the bare base64 payload, without the data: prefix.
        image = image.split(",")[-1].strip()
        try:
            raw = base64.b64decode(image, validate=True)
        except (binascii.Error, ValueError):
            return error_response("INVALID_IMAGE", "İmza okunamadı.", status=400)
        if not raw or len(raw) > MAX_SIGNATURE_BYTES:
            return error_response(
                "INVALID_IMAGE", "İmza boş veya 2 MB'tan büyük.", status=400
            )

        image_field, name_field = SIGNATURE_FIELDS[kind]
        form.write(
            {
                image_field: image,
                name_field: (body.get("name") or "").strip()[:128],
            }
        )
        return ok_response(
            {
                "id": form.id,
                "signed": bool(form.signed),
                "customer_signed": bool(form.customer_signature),
                "staff_signed": bool(form.staff_signature),
            }
        )

    @http.route(
        API_PREFIX + "/forms/<int:form_id>/complete",
        type="http",
        auth="none",
        methods=["POST"],
        csrf=False,
        save_session=False,
    )
    @require_token
    @idempotent
    def form_complete(self, user, form_id, **kwargs):
        denied = access_error("field.operation.forms", "Form tamamlama")
        if denied:
            return denied
        form = request.env[FORMS].browse(form_id)
        if not form.exists() or not form.has_access("read"):
            return error_response("NOT_FOUND", "Form bulunamadı.", status=404)
        if not form.has_access("write"):
            return error_response("FORBIDDEN", "Bu forma erişim yok.", status=403)
        conflict = conflict_error(
            form, "Form", lambda: _form_payload(form), body=get_body()
        )
        if conflict:
            return conflict
        if form.status == "completed":
            return ok_response(_form_payload(form))
        if form.status != "new":
            return error_response(
                "FORM_CLOSED", "Kapanmış form tamamlanamaz.", status=409
            )
        if not form.signed:
            return error_response(
                "SIGNATURE_REQUIRED",
                "Müşteri ve personel imzası olmadan form tamamlanamaz.",
                status=400,
            )
        try:
            form.action_completed()
        except AccessError:
            return error_response(
                "FORBIDDEN", "Bu formu tamamlama yetkin yok.", status=403
            )
        return ok_response(_form_payload(form))
