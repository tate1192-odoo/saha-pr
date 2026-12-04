from odoo import http
from odoo.exceptions import AccessDenied
from odoo.http import request

from .common import (
    API_PREFIX,
    employee_of,
    error_response,
    get_body,
    ok_response,
    require_token,
)

TOKEN_MODEL = "field.operation.mobile.token"
ATTEMPT_MODEL = "field.operation.mobile.login.attempt"
MANAGER_GROUPS = (
    "field_operation.service_group_manager",
    "field_operation.service_group_all",
)


def user_payload(user):
    employee = employee_of(user)
    return {
        "id": user.id,
        "name": user.name,
        "login": user.login,
        "email": user.email or user.login,
        "employee_id": employee.id if employee else None,
        "role": "manager"
        if any(user.has_group(group) for group in MANAGER_GROUPS)
        else "worker",
    }


class FieldOperationMobileAuth(http.Controller):
    @http.route(
        API_PREFIX + "/auth/login",
        type="http",
        auth="none",
        methods=["POST"],
        csrf=False,
        save_session=False,
    )
    def login(self, **kwargs):
        body = get_body()
        login = (body.get("login") or "").strip()
        password = body.get("password") or ""
        if not login or not password:
            return error_response(
                "MISSING_CREDENTIALS", "E-posta ve şifre zorunlu.", status=400
            )

        attempts = request.env[ATTEMPT_MODEL].sudo()
        ip = request.httprequest.remote_addr or ""
        if attempts.is_limited(login, ip):
            return error_response(
                "TOO_MANY_ATTEMPTS",
                "Çok fazla hatalı deneme. 15 dakika sonra tekrar dene.",
                status=429,
            )

        credential = {"type": "password", "login": login, "password": password}
        try:
            auth_info = (
                request.env["res.users"].sudo().authenticate(credential, None) or {}
            )
        except AccessDenied:
            # Wrong password, inactive user or a blocked login: one shape for
            # the client, and never a 403 that looks like a server fault.
            auth_info = {}
        uid = auth_info.get("uid") if isinstance(auth_info, dict) else auth_info
        user = request.env["res.users"].sudo().browse(uid) if uid else None

        if not user or not user.exists() or not user.active:
            attempts.register(login, ip, False)
            return error_response(
                "INVALID_CREDENTIALS", "E-posta veya şifre hatalı.", status=401
            )

        attempts.register(login, ip, True)
        tokens = (
            request.env[TOKEN_MODEL]
            .sudo()
            .issue_pair(
                user,
                device_name=(body.get("device_name") or "").strip()[:64],
                app_version=(body.get("app_version") or "").strip()[:32],
            )
        )
        tokens["user"] = user_payload(user)
        return ok_response(tokens)

    @http.route(
        API_PREFIX + "/auth/refresh",
        type="http",
        auth="none",
        methods=["POST"],
        csrf=False,
        save_session=False,
    )
    def refresh(self, **kwargs):
        body = get_body()
        token_model = request.env[TOKEN_MODEL].sudo()
        record = token_model.find_valid(body.get("refresh_token") or "", "refresh")
        if not record or not record.user_id.active:
            return error_response(
                "INVALID_REFRESH_TOKEN", "Yenileme anahtarı geçersiz.", status=401
            )

        user = record.user_id
        tokens = token_model.issue_pair(
            user,
            device_name=record.device_name,
            app_version=record.app_version,
        )
        # Rotation: the presented refresh token dies with the pair it produced.
        record.revoke()
        tokens["user"] = user_payload(user)
        return ok_response(tokens)

    @http.route(
        API_PREFIX + "/auth/logout",
        type="http",
        auth="none",
        methods=["POST"],
        csrf=False,
        save_session=False,
    )
    @require_token
    def logout(self, user, **kwargs):
        body = get_body()
        token_model = request.env[TOKEN_MODEL].sudo()
        token_model.revoke_raw(
            request.httprequest.headers.get("Authorization", "")[7:].strip()
        )
        if body.get("refresh_token"):
            token_model.revoke_raw(body["refresh_token"], "refresh")
        return ok_response({"logged_out": True})

    @http.route(
        API_PREFIX + "/me",
        type="http",
        auth="none",
        methods=["GET"],
        csrf=False,
        save_session=False,
    )
    @require_token
    def me(self, user, **kwargs):
        return ok_response(user_payload(user))
