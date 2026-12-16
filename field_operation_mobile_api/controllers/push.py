# field_operation_mobile_api/controllers/push.py

from odoo import http
from odoo.http import request

from .common import (
    API_PREFIX,
    error_response,
    get_body,
    ok_response,
    require_token,
)

DEVICE_MODEL = "field.operation.push.device"
TARGET_TYPES = ("fid", "token")
PLATFORMS = ("android", "ios")
TARGET_MAX = 4096


class FieldOperationMobilePush(http.Controller):
    @http.route(
        API_PREFIX + "/device/push",
        type="http",
        auth="none",
        methods=["POST"],
        csrf=False,
        save_session=False,
    )
    @require_token
    def register_push(self, user, **kwargs):
        """Remember where to reach this user's phone (FID or legacy token).

        The app calls this on every start with the same target; the row is
        refreshed in place and moves to the user now signed in on the phone.
        """
        body = get_body()
        target = (body.get("target") or "").strip()
        if not target or len(target) > TARGET_MAX:
            return error_response("INVALID_TARGET", "Push hedefi zorunlu.", status=400)
        target_type = (body.get("target_type") or "fid").strip()
        if target_type not in TARGET_TYPES:
            return error_response(
                "INVALID_TARGET_TYPE", "Geçersiz push hedef tipi.", status=400
            )
        platform = (body.get("platform") or "android").strip()
        if platform not in PLATFORMS:
            return error_response("INVALID_PLATFORM", "Geçersiz platform.", status=400)
        device = (
            request.env[DEVICE_MODEL]
            .sudo()
            .register(
                user,
                target,
                target_type=target_type,
                platform=platform,
                device_name=body.get("device_name"),
                app_version=body.get("app_version"),
            )
        )
        return ok_response({"device_id": device.id, "target_type": device.target_type})

    @http.route(
        API_PREFIX + "/device/push/unregister",
        type="http",
        auth="none",
        methods=["POST"],
        csrf=False,
        save_session=False,
    )
    @require_token
    def unregister_push(self, user, **kwargs):
        """The user signed out: stop sending notifications to this phone."""
        body = get_body()
        target = (body.get("target") or "").strip()
        if not target:
            return error_response("INVALID_TARGET", "Push hedefi zorunlu.", status=400)
        request.env[DEVICE_MODEL].sudo().unregister(user, target)
        return ok_response({"unregistered": True})
