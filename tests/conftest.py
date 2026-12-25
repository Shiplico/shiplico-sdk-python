from __future__ import annotations

from collections.abc import Callable
from typing import Any

import httpx
import pytest

from shiplico import Shiplico

Answer = httpx.Response | Exception
MakeClient = Callable[..., Shiplico]

ORDER: dict[str, Any] = {
    "@id": "/orders/1001",
    "@type": "Order",
    "id": "1001",
    "reference": "CMD-1001",
    "status": "blocked",
    "problems": [
        {
            "@type": "Problem",
            "code": "phone_missing",
            "field": "Phone",
            "expected": "A number that works",
            "action": "Ask the buyer for the number.",
            "blocking": True,
        }
    ],
    "parcels": ["/parcels/K7M2PQ9XWA"],
    "placedAt": "2027-01-15T10:30:00+01:00",
    "importedAt": "2027-01-15T10:31:00+01:00",
}


@pytest.fixture
def requests() -> list[httpx.Request]:
    return []


@pytest.fixture
def delays(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    delays: list[float] = []
    monkeypatch.setattr("time.sleep", delays.append)
    return delays


@pytest.fixture
def client(requests: list[httpx.Request], delays: list[float]) -> MakeClient:
    """Makes a client that gets prepared answers and keeps the requests."""

    def make(*answers: Answer, **options: Any) -> Shiplico:
        left = [*answers]

        def answer(request: httpx.Request) -> httpx.Response:
            requests.append(request)
            next_answer = left.pop(0)
            if isinstance(next_answer, Exception):
                raise next_answer
            return next_answer

        http_client = httpx.Client(transport=httpx.MockTransport(answer))
        base_url = "https://api.example.com/"
        return Shiplico("shiplico_test", http_client=http_client, base_url=base_url, **options)

    return make
