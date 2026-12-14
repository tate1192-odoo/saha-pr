# field_operation_mobile_api/models/push_device.py

from odoo import api, fields, models

TARGET_TYPES = [
    ("fid", "Firebase Installation ID"),
    ("token", "FCM registration token"),
]
PLATFORMS = [("android", "Android"), ("ios", "iOS")]


class FieldOperationPushDevice(models.Model):
    """One phone that asked to receive push notifications for a user.

    ``target`` is a Firebase Installation ID (FID) on current app builds;
    older builds upload a classic FCM registration token instead, hence
    ``target_type``. The target identifies the app *installation*: when
    another worker signs in on the same phone, the row moves to that user
    instead of notifying both.
    """

    _name = "field.operation.push.device"
    _description = "Field Operation Push Device"
    _order = "id desc"
    _rec_name = "target"

    user_id = fields.Many2one(
        "res.users", required=True, ondelete="cascade", index=True
    )
    platform = fields.Selection(PLATFORMS, required=True, default="android")
    target = fields.Char(required=True, index=True, copy=False)
    target_type = fields.Selection(
        TARGET_TYPES, required=True, default="fid", index=True
    )
    device_name = fields.Char()
    app_version = fields.Char()
    registered_at = fields.Datetime(required=True, default=fields.Datetime.now)

    _target_uniq = models.Constraint(
        "unique (target)",
        "This push target is already registered.",
    )

    @api.model
    def register(
        self,
        user,
        target,
        target_type="fid",
        platform="android",
        device_name=None,
        app_version=None,
    ):
        """Store or refresh ``target`` for ``user``; returns the device row.

        A refresh bumps ``registered_at``: the app re-sends its FID on every
        start, so an old timestamp means the phone stopped reporting.
        """
        device = self.sudo().search([("target", "=", target)], limit=1)
        values = {
            "user_id": user.id,
            "target_type": target_type,
            "platform": platform,
            "device_name": (device_name or "")[:64] or False,
            "app_version": (app_version or "")[:32] or False,
            "registered_at": fields.Datetime.now(),
        }
        if device:
            device.write(values)
        else:
            device = self.sudo().create(dict(values, target=target))
        return device

    @api.model
    def unregister(self, user, target):
        """Forget a target the signing-out user no longer wants to hear from.

        Scoped to ``user`` on purpose: a phone that now belongs to someone
        else must not be dropped by the previous worker's logout.
        """
        devices = self.sudo().search(
            [("user_id", "=", user.id), ("target", "=", target)]
        )
        count = len(devices)
        devices.unlink()
        return bool(count)
