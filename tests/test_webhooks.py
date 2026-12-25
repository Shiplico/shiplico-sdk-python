from __future__ import annotations

import base64
import hashlib
import hmac
import time

import pytest

from shiplico import SignatureVerificationError, construct_event

SECRET = "whsec_MfKQ9r8GKYqrTwjUPD8ILPZIo2LaLaSw"
PAYLOAD = '{"type":"label.created","timestamp":"2026-12-25T09:30:00+00:00","data":{"order":{"id":"1001"}}}'


def sign(age: int = 0, secret: str = SECRET) -> dict[str, str]:
    timestamp = int(time.time()) - age
    key = base64.b64decode(secret[6:])
    digest = hmac.new(key, f"msg_1.{timestamp}.{PAYLOAD}".encode(), hashlib.sha256).digest()
    signature = "v1," + base64.b64encode(digest).decode()
    return {"Webhook-Id": "msg_1", "Webhook-Timestamp": str(timestamp), "Webhook-Signature": signature}


def test_it_reads_a_signed_message() -> None:
    event = construct_event(PAYLOAD.encode(), sign(), SECRET)

    assert event.id == "msg_1"
    assert event.type == "label.created"
    assert event.timestamp.year == 2026
    assert event.data["order"]["id"] == "1001"


def test_it_knows_the_signature_of_the_specification() -> None:
    headers = {
        "webhook-id": "msg_p5jXN8AQM9LWM0D4loKWxJek",
        "webhook-timestamp": "1614265330",
        "webhook-signature": "v1,g0hM9SsE+OTPJTGt/tmIKtSyZlE3uFJELVlNIOLJ1OE=",
    }

    with pytest.raises(SignatureVerificationError, match="too old"):
        construct_event('{"test": 2432232314}', headers, SECRET)


def test_one_valid_signature_is_enough() -> None:
    headers = sign()
    headers["Webhook-Signature"] = "v1,b3RoZXI= " + headers["Webhook-Signature"]

    assert construct_event(PAYLOAD, headers, SECRET).id == "msg_1"


@pytest.mark.parametrize(
    ("payload", "headers", "secret"),
    [
        pytest.param('{"type":"label.refused"}', {}, SECRET, id="another body"),
        pytest.param(PAYLOAD, {"Webhook-Id": "msg_2"}, SECRET, id="another identifier"),
        pytest.param(PAYLOAD, {}, "whsec_c2VjcmV0", id="another secret"),
        pytest.param(PAYLOAD, sign(secret=""), "", id="an empty secret"),
        pytest.param(PAYLOAD, {"Webhook-Signature": ""}, SECRET, id="no signature"),
        pytest.param(PAYLOAD, sign(age=310), SECRET, id="an old message"),
        pytest.param(PAYLOAD, sign(age=-310), SECRET, id="a message of the future"),
    ],
)
def test_it_refuses_the_rest(payload: str, headers: dict[str, str], secret: str) -> None:
    with pytest.raises(SignatureVerificationError):
        construct_event(payload, {**sign(), **headers}, secret)
