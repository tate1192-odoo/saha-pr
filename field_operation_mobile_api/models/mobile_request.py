import json
from datetime import timedelta

from odoo import api, fields, models

#: A replay older than this is not worth keeping; the offline queue retries
#: within minutes, not weeks.
REQUEST_TTL_DAYS = 30


class FieldOperationMobileRequest(models.Model):
    """Cached successful responses for writes tagged with a client request id.

    The Flutter outbox sends ``X-Client-Request-Id`` with every replayed write.
    If the server processed the write but the response was lost, the retry
    carries the same key and must receive the original response instead of
    writing twice.
    """

    _name = "field.operation.mobile.request"
    _description = "Field Operation Mobile Idempotency Record"
    _order = "id desc"

    request_key = fields.Char(required=True, index=True)
    user_id = fields.Many2one(
        "res.users", required=True, index=True, ondelete="cascade"
    )
    endpoint = fields.Char(required=True)
    payload = fields.Text(required=True)

    # Odoo 19 replaced _sql_constraints with models.Constraint.
    _unique_user_request = models.Constraint(
        "UNIQUE(user_id, request_key)",
        "Bu istek kimliği bu kullanıcı için zaten kayıtlı.",
    )

    @api.model
    def find_payload(self, user, request_key):
        """The stored ``data`` payload for a replay, or None."""
        record = self.sudo().search(
            [("user_id", "=", user.id), ("request_key", "=", request_key)],
            limit=1,
        )
        if not record:
            return None
        try:
            return json.loads(record.payload)
        except (TypeError, ValueError):
            return None

    @api.model
    def remember(self, user, request_key, endpoint, data):
        """Cache a successful response.

        A plain INSERT ... ON CONFLICT DO NOTHING: no ORM savepoint (which
        would flush pending writes and break Odoo's read-only test cursor) and
        no broad exception handler swallowing a retryable transaction error.
        Concurrent replays of the same key simply lose the insert race.
        """
        now = fields.Datetime.now()
        self.env.cr.execute(
            """
            INSERT INTO field_operation_mobile_request
                (request_key, user_id, endpoint, payload,
                 create_uid, create_date, write_uid, write_date)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (user_id, request_key) DO NOTHING
            """,
            (
                request_key,
                user.id,
                endpoint,
                json.dumps(data, default=str),
                user.id,
                now,
                user.id,
                now,
            ),
        )
        return data

    @api.model
    def purge(self, days=REQUEST_TTL_DAYS):
        """Drop old records so the log does not grow forever (daily cron)."""
        deadline = fields.Datetime.now() - timedelta(days=days)
        self.sudo().search([("create_date", "<", deadline)]).unlink()
        return True
