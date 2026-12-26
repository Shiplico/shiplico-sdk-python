from __future__ import annotations

import base64
import binascii
import hashlib
import hmac
import json
import time
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from ._errors import SignatureVerificationError


@dataclass(frozen=True)
class WebhookEvent:
    """A message that Shiplico sent to your server."""

    id: str
    """Stays the same when Shiplico sends the message again."""
    type: str
    """label.created, label.refused, label.cancelled, return.created, batch.completed,
    delivery_modes.updated or ping."""
    timestamp: datetime
    data: dict[str, Any]


def construct_event(
    payload: bytes | str, headers: Mapping[str, str], secret: str, *, tolerance: int = 300
) -> WebhookEvent:
    """Checks the signature of a message, then reads it.

    The ``payload`` is the body exactly as you received it. The ``secret`` starts with "whsec_".
    The ``tolerance`` is the age of the oldest message to accept, in seconds.

    See https://github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md
    """
    body = payload.encode() if isinstance(payload, str) else payload
    lower = {name.lower(): value for name, value in headers.items()}
    id, timestamp, signatures = (
        lower.get(f"webhook-{name}", "") for name in ("id", "timestamp", "signature")
    )
    if not id or not signatures or not timestamp.isdecimal():
        raise SignatureVerificationError("A header of the signature is missing.")

    try:
        key = base64.b64decode(secret.removeprefix("whsec_"), validate=True)
    except binascii.Error:
        key = b""
    # Anyone can sign with an empty secret.
    if not key:
        raise SignatureVerificationError("The secret is empty or badly copied.")

    digest = hmac.new(key, f"{id}.{timestamp}.".encode() + body, hashlib.sha256).digest()
    expected = b"v1," + base64.b64encode(digest)
    if not any(hmac.compare_digest(expected, signature.encode()) for signature in signatures.split(" ")):
        raise SignatureVerificationError("The signature does not match the message.")
    if abs(time.time() - int(timestamp)) > tolerance:
        raise SignatureVerificationError("The message is too old.")

    message = json.loads(body)
    return WebhookEvent(id, message["type"], datetime.fromisoformat(message["timestamp"]), message["data"])
