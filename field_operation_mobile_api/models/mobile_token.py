import hashlib
import secrets
from datetime import timedelta

from odoo import api, fields, models

ACCESS_TTL = timedelta(hours=12)
REFRESH_TTL = timedelta(days=30)


class FieldOperationMobileToken(models.Model):
    """Bearer token issued to a mobile device.

    Only the SHA-256 digest is stored: a database dump exposes no usable
    token. The raw value leaves the server exactly once, in the login
    response.
    """

    _name = "field.operation.mobile.token"
    _description = "Field Operation Mobile Token"
    _order = "id desc"

    token_hash = fields.Char(required=True, index=True, copy=False)
    token_type = fields.Selection(
        [("access", "Access"), ("refresh", "Refresh")],
        required=True,
        index=True,
    )
    user_id = fields.Many2one(
        "res.users", required=True, ondelete="cascade", index=True
    )
    expires_at = fields.Datetime(required=True, index=True)
    revoked = fields.Boolean(default=False, index=True)
    device_name = fields.Char()
    app_version = fields.Char()

    @staticmethod
    def _digest(raw):
        return hashlib.sha256(raw.encode()).hexdigest()

    @api.model
    def _issue(self, user, token_type, ttl, device_name=None, app_version=None):
        raw = secrets.token_urlsafe(48)
        self.create(
            {
                "token_hash": self._digest(raw),
                "token_type": token_type,
                "user_id": user.id,
                "expires_at": fields.Datetime.now() + ttl,
                "device_name": device_name or False,
                "app_version": app_version or False,
            }
        )
        return raw

    @api.model
    def issue_pair(self, user, device_name=None, app_version=None):
        return {
            "access_token": self._issue(
                user, "access", ACCESS_TTL, device_name, app_version
            ),
            "refresh_token": self._issue(
                user, "refresh", REFRESH_TTL, device_name, app_version
            ),
            "expires_in": int(ACCESS_TTL.total_seconds()),
        }

    @api.model
    def find_valid(self, raw, token_type="access"):
        """Return the token record for a raw value, or an empty recordset."""
        if not raw:
            return self.browse()
        return self.sudo().search(
            [
                ("token_hash", "=", self._digest(raw)),
                ("token_type", "=", token_type),
                ("revoked", "=", False),
                ("expires_at", ">", fields.Datetime.now()),
            ],
            limit=1,
        )

    @api.model
    def revoke_raw(self, raw, token_type="access"):
        record = self.find_valid(raw, token_type)
        if record:
            record.write({"revoked": True})
        return bool(record)

    def revoke(self):
        self.write({"revoked": True})
        return True
