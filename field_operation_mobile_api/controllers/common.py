import functools
import json

from odoo import fields
from odoo.http import request

API_PREFIX = "/api/mobile/v1"
CORS_PARAM = "field_operation_mobile_api.cors_origins"
TOKEN_MODEL = "field.operation.mobile.token"
REQUEST_MODEL = "field.operation.mobile.request"
REQUEST_ID_HEADER = "X-Client-Request-Id"
WRITE_DATE_HEADER = "X-Expected-Write-Date"
MAX_REQUEST_KEY_LEN = 128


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


def error_response(code, message, status=400, details=None):
    error = {"code": code, "message": message}
    if details is not None:
        error["details"] = details
    return json_response({"ok": False, "error": error}, status=status)


def ok_response(data):
    return json_response({"ok": True, "data": data})


def client_request_id():
    """The offline queue's idempotency key; empty for an online write."""
    return (request.httprequest.headers.get(REQUEST_ID_HEADER) or "").strip()[
        :MAX_REQUEST_KEY_LEN
    ]


def _ok_data(response):
    """``data`` of a successful JSON response, or None for errors/HTML.

    Only successes are cached: a 401 or 5xx must be retried for real on the
    next flush instead of being replayed forever.
    """
    if getattr(response, "status_code", None) != 200:
        return None
    try:
        body = json.loads(response.get_data(as_text=True))
    except (AttributeError, TypeError, ValueError):
        return None
    if isinstance(body, dict) and body.get("ok") is True:
        return body.get("data")
    return None


def idempotent(fn):
    """Replay the stored response for a repeated ``X-Client-Request-Id``.

    Apply **inside** ``@require_token`` so ``kwargs['user']`` is the
    authenticated user. Only POST write endpoints are decorated; reads and
    auth endpoints must never be cached.
    """

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        key = client_request_id()
        user = kwargs.get("user")
        if not key or user is None:
            return fn(*args, **kwargs)
        model = request.env[REQUEST_MODEL].sudo()
        cached = model.find_payload(user, key)
        if cached is not None:
            return ok_response(cached)
        response = fn(*args, **kwargs)
        data = _ok_data(response)
        if data is not None:
            model.remember(user, key, request.httprequest.path, data)
        return response

    return wrapper


def expected_write_date(body=None):
    """The record version the client based its offline edit on.

    Accepted as the ``X-Expected-Write-Date`` header or as an
    ``expected_write_date`` member of the JSON body (the original API draft
    used the body form). Empty means the client did not opt in.
    """
    header = (request.httprequest.headers.get(WRITE_DATE_HEADER) or "").strip()
    if header:
        return header
    if body:
        return (body.get("expected_write_date") or "").strip()
    return ""


def conflict_error(record, label, current_payload, body=None):
    """409 with the current record when the office changed it meanwhile.

    Opt-in only: without a version from the client the API behaves exactly as
    before, so older mobile builds keep working.
    """
    expected = expected_write_date(body)
    if not expected:
        return None
    current = fields.Datetime.to_string(record.write_date) if record.write_date else ""
    if expected == current:
        return None
    return error_response(
        "CONFLICT",
        f"{label} siz okurken ofiste değişti. Yenileyip tekrar deneyin.",
        status=409,
        details={"write_date": current, "current": current_payload()},
    )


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
