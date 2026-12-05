import functools
import json

from odoo.http import request

API_PREFIX = "/api/mobile/v1"
CORS_PARAM = "field_operation_mobile.cors_origins"
TOKEN_MODEL = "field.operation.mobile.token"


def get_body():
    raw = request.httprequest.data
    if not raw:
        return {}
    try:
        return json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return {}


def _cors_headers():
    """CORS is off unless the operator whitelists an origin.

    Native clients never need it; a web build served from another host does.
    A blanket ``*`` on a token API is not worth the convenience.
    """
    origin = request.httprequest.headers.get("Origin")
    if not origin:
        return []
    allowed = (
        request.env["ir.config_parameter"].sudo().get_param(CORS_PARAM, "").split(",")
    )
    if origin not in [item.strip() for item in allowed if item.strip()]:
        return []
    return [
        ("Access-Control-Allow-Origin", origin),
        ("Vary", "Origin"),
        ("Access-Control-Allow-Headers", "Authorization, Content-Type"),
        ("Access-Control-Allow-Methods", "GET, POST, OPTIONS"),
    ]


def json_response(payload, status=200):
    response = request.make_json_response(payload, status=status)
    for name, value in _cors_headers():
        response.headers[name] = value
    return response


def error_response(code, message, status=400):
    return json_response(
        {"ok": False, "error": {"code": code, "message": message}}, status=status
    )


def ok_response(data):
    return json_response({"ok": True, "data": data})


def access_error(model, label):
    """JSON 403 when the user has no ACL on ``model`` at all.

    Without this the ORM raises AccessError and Odoo answers with a bare 403
    body the app can only show as "invalid response"; the field worker needs to
    read "yetkin yok, gruba ekle" instead.
    """
    if request.env[model].has_access("read"):
        return None
    return error_response(
        "NO_ACCESS",
        f"{label}: bu kullanıcının yetkisi yok. Odoo'da kullanıcıyı "
        f"Service/Field Worker grubuna ekleyin.",
        status=403,
    )


def employee_of(user):
    """Employee linked to ``user`` inside that user's own company.

    ``user.employee_id`` computes against the *caller's* environment company;
    on an unauthenticated request that is the public user's company, so the
    compute returns nothing. Ask the database directly instead.
    """
    return (
        request.env["hr.employee"]
        .sudo()
        .search(
            [("user_id", "=", user.id), ("company_id", "=", user.company_id.id)],
            limit=1,
        )
    )


def bearer_token():
    header = request.httprequest.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return ""
    return header[7:].strip()


def require_token(fn):
    """Resolve the bearer token, then call ``fn`` with the user recordset.

    The request environment is switched to that user so every ORM call in the
    controller honours record rules: a field worker can only touch their own
    jobs, exactly like in the web client.
    """

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        raw = bearer_token()
        record = request.env[TOKEN_MODEL].sudo().find_valid(raw)
        if not record:
            return error_response(
                "UNAUTHORIZED", "Oturum geçersiz veya süresi dolmuş.", status=401
            )
        user = record.user_id.sudo()
        if not user.active:
            return error_response("UNAUTHORIZED", "Kullanıcı pasif.", status=401)
        request.update_env(user=user)
        return fn(*args, user=user, **kwargs)

    return wrapper
