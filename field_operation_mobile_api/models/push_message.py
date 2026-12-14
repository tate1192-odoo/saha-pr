# field_operation_mobile_api/models/push_message.py

import json
import logging
from datetime import timedelta

from odoo import api, fields, models

_logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 5
KEEP_DAYS = 30


class FieldOperationPushMessage(models.Model):
    """Outgoing push queue: one row per user notification.

    Enqueued by the Odoo event (job assigned, job cancelled...), delivered
    by ``_cron_send`` — triggered right after the commit and every five
    minutes as a safety net, so a lost trigger never loses a notification.
    """

    _name = "field.operation.push.message"
    _description = "Field Operation Push Message"
    _order = "id desc"

    user_id = fields.Many2one(
        "res.users", required=True, ondelete="cascade", index=True
    )
    title = fields.Char(required=True)
    body = fields.Char()
    # JSON object of string pairs: the data payload of the notification.
    data = fields.Text()
    state = fields.Selection(
        [
            ("pending", "Pending"),
            ("sent", "Sent"),
            ("failed", "Failed"),
            ("skipped", "Skipped"),
        ],
        required=True,
        default="pending",
        index=True,
    )
    attempts = fields.Integer(default=0)
    error = fields.Char()
    sent_at = fields.Datetime()

    @api.model
    def _enqueue(self, users, title, body=None, data=None):
        """Queue one notification per user that has a phone registered.

        Users without a device are left out instead of producing rows that
        can only end as "skipped": the office assigns jobs to people who may
        never install the app.
        """
        users = users.sudo().filtered(lambda user: user.active and not user.share)
        if not users:
            return self.browse()
        devices = (
            self.env["field.operation.push.device"]
            .sudo()
            .search([("user_id", "in", users.ids)])
        )
        recipients = users.filtered(lambda user: user in devices.user_id)
        if not recipients:
            return self.browse()
        messages = self.sudo().create(
            [
                {
                    "user_id": user.id,
                    "title": title,
                    "body": body or False,
                    "data": json.dumps(data) if data else False,
                }
                for user in recipients
            ]
        )
        self._trigger_send()
        return messages

    @api.model
    def _trigger_send(self):
        """Wake the send cron now instead of waiting for its five minutes."""
        cron = self.env.ref(
            "field_operation_mobile_api.ir_cron_push_send", raise_if_not_found=False
        )
        if cron:
            cron.sudo()._trigger()

    def _send(self):
        """Deliver the pending messages of the recordset, oldest first."""
        Fcm = self.env["field.operation.push.fcm"]
        Device = self.env["field.operation.push.device"]
        for message in self.filtered(lambda item: item.state == "pending"):
            devices = Device.sudo().search([("user_id", "=", message.user_id.id)])
            if not devices:
                message.write({"state": "skipped", "error": "no device registered"})
                continue
            data = json.loads(message.data) if message.data else {}
            delivered, invalid, errors = False, 0, []
            for device in devices:
                ok, gone, error = Fcm.send(
                    device, message.title, message.body or "", data
                )
                if ok:
                    delivered = True
                elif gone:
                    # FCM does not know this installation any more (app
                    # uninstalled, FID rotated): the row has served its purpose.
                    device.unlink()
                    invalid += 1
                    errors.append(error or "unregistered")
                else:
                    errors.append(error or "send failed")
            attempts = message.attempts + 1
            values = {
                "attempts": attempts,
                "error": "; ".join(errors)[:500] or False,
            }
            if delivered:
                values.update(
                    {"state": "sent", "sent_at": fields.Datetime.now(), "error": False}
                )
            elif invalid == len(devices):
                # Every target was gone: nothing left to retry.
                values["state"] = "failed"
            elif attempts >= MAX_ATTEMPTS:
                values["state"] = "failed"
            message.write(values)
        return True

    @api.model
    def _cron_send(self, limit=200):
        pending = self.sudo().search(
            [("state", "=", "pending")], order="id asc", limit=limit
        )
        pending._send()
        return True

    @api.model
    def _cron_purge(self):
        """Drop finished rows older than a month; pending ones are kept."""
        limit = fields.Datetime.now() - timedelta(days=KEEP_DAYS)
        stale = self.sudo().search(
            [("state", "!=", "pending"), ("create_date", "<", limit)]
        )
        stale.unlink()
        return True
