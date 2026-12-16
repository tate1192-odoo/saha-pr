# field_operation_mobile_api/models/push_fcm.py

"""FCM HTTP v1 sender: Odoo signs the service-account JWT and posts itself.

No gateway and no extra service: the company's own Firebase project sends
the notification. Configuration is one system parameter,
``field_operation.push.service_account``, holding the service-account JSON
inline or the path of the key file on the server (preferred in production:
the file stays out of the database and its dumps, readable by the Odoo user
only).

The payload targets a Firebase Installation ID (``fid``) on current app
builds and a classic registration token (``token``) on older ones — the two
only differ in the JSON key, the endpoint is the same.
"""

import base64
import hashlib
import json
import logging
import os
import time

import requests
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

from odoo import api, models

_logger = logging.getLogger(__name__)

SCOPE = "https://www.googleapis.com/auth/firebase.messaging"
FCM_URL = "https://fcm.googleapis.com"
TIMEOUT = 15
SERVICE_ACCOUNT_PARAM = "field_operation.push.service_account"
# Notification channel the Flutter app creates; anything else lands in the
# system "miscellaneous" bucket on Android 8+.
ANDROID_CHANNEL = "saha_jobs"
REQUIRED_KEYS = (
    "type",
    "project_id",
    "private_key",
    "client_email",
    "token_uri",
)
# Access tokens per (database, client e-mail, key digest): valid one hour,
# reused until five minutes before they expire.
_TOKENS = {}


def _b64(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


class FieldOperationPushFcm(models.AbstractModel):
    _name = "field.operation.push.fcm"
    _description = "Field Operation Push (Firebase Cloud Messaging HTTP v1)"

    @api.model
    def _service_account(self):
        """The parsed service-account key, or None when push is off."""
        raw = (
            self.env["ir.config_parameter"].sudo().get_param(SERVICE_ACCOUNT_PARAM)
            or ""
        ).strip()
        if not raw:
            return None
        if not raw.startswith("{"):
            path = os.path.expanduser(raw)
            if not os.path.isfile(path):
                _logger.warning(
                    "field_operation.push.service_account: %s is not a file", path
                )
                return None
            with open(path, encoding="utf-8") as handle:
                raw = handle.read()
        try:
            data = json.loads(raw)
        except ValueError:
            _logger.warning("field_operation.push.service_account is not JSON")
            return None
        if data.get("type") != "service_account" or any(
            not data.get(key) for key in REQUIRED_KEYS
        ):
            _logger.warning(
                "field_operation.push.service_account is not a service account key"
            )
            return None
        return data

    @api.model
    def _access_token(self, account):
        digest = hashlib.sha256(account["private_key"].encode()).hexdigest()
        cache_key = (self.env.cr.dbname, account["client_email"], digest)
        cached = _TOKENS.get(cache_key)
        if cached and cached[1] > time.time() + 300:
            return cached[0]
        now = int(time.time())
        header = _b64(json.dumps({"alg": "RS256", "typ": "JWT"}).encode())
        claims = _b64(
            json.dumps(
                {
                    "iss": account["client_email"],
                    "scope": SCOPE,
                    "aud": account["token_uri"],
                    "iat": now,
                    "exp": now + 3600,
                }
            ).encode()
        )
        private_key = serialization.load_pem_private_key(
            account["private_key"].encode(), password=None
        )
        signature = _b64(
            private_key.sign(
                f"{header}.{claims}".encode(),
                padding.PKCS1v15(),
                hashes.SHA256(),
            )
        )
        response = requests.post(
            account["token_uri"],
            timeout=TIMEOUT,
            data={
                "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
                "assertion": f"{header}.{claims}.{signature}",
            },
        )
        response.raise_for_status()
        payload = response.json()
        _TOKENS[cache_key] = (
            payload["access_token"],
            now + int(payload.get("expires_in", 3600)),
        )
        return payload["access_token"]

    @api.model
    def _message(self, device, title, body, data):
        """The ``messages:send`` body for one device.

        ``device.target_type`` is ``fid`` or ``token``, exactly the JSON key
        FCM expects for that kind of target.
        """
        return {
            "message": {
                device.target_type: device.target,
                "notification": {"title": title, "body": body or ""},
                "data": {str(key): str(value) for key, value in (data or {}).items()},
                "android": {
                    "priority": "high",
                    "notification": {
                        "channel_id": ANDROID_CHANNEL,
                        "sound": "default",
                    },
                },
                "apns": {"payload": {"aps": {"sound": "default"}}},
            }
        }

    @api.model
    def send(self, device, title, body=None, data=None):
        """Deliver one notification to ``device``.

        Returns ``(delivered, invalid, error)``: ``invalid`` is True when FCM
        does not know the target any more (the row can go), ``error`` is the
        reason kept on the queued message for the administrator.
        """
        account = self._service_account()
        if not account:
            return False, False, "push is not configured"
        try:
            token = self._access_token(account)
        except Exception as exc:  # noqa: BLE001 - key/network trouble: retry later
            _logger.warning("FCM access token failed: %s", exc)
            return False, False, f"authentication failed: {exc}"
        url = f"{FCM_URL}/v1/projects/{account['project_id']}/messages:send"
        try:
            response = requests.post(
                url,
                timeout=TIMEOUT,
                headers={"Authorization": f"Bearer {token}"},
                json=self._message(device, title, body, data),
            )
        except requests.RequestException as exc:
            _logger.warning("FCM request failed: %s", exc)
            return False, False, f"network error: {exc}"
        if response.status_code == 200:
            return True, False, None
        error = self._error_text(response)
        if response.status_code == 404 or "UNREGISTERED" in error:
            return False, True, error
        _logger.warning("FCM refused (%s): %s", response.status_code, error[:300])
        return False, False, error

    @api.model
    def _error_text(self, response):
        """Short reason from an FCM error response (never echoes the target)."""
        try:
            error = response.json().get("error") or {}
        except ValueError:
            error = {}
        text = error.get("message") or response.text or ""
        details = error.get("details") or []
        codes = [
            str(item.get("errorCode"))
            for item in details
            if isinstance(item, dict) and item.get("errorCode")
        ]
        if codes:
            text = f"{codes[0]}: {text}"
        return text[:500]
