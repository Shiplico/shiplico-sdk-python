from __future__ import annotations

import httpx

from .conftest import MakeClient

ENDPOINT = {
    "id": "01a2ae44",
    "url": "https://shop.example.com/hook",
    "events": ["label.created"],
    "paused": False,
}


def test_it_manages_the_addresses(client: MakeClient, requests: list[httpx.Request]) -> None:
    endpoints = client(
        httpx.Response(201, json={**ENDPOINT, "secret": "whsec_c2VjcmV0"}),
        httpx.Response(200, json={"totalItems": 1, "member": [ENDPOINT]}),
        httpx.Response(200, json=ENDPOINT),
        httpx.Response(200, json=ENDPOINT),
        httpx.Response(204),
    ).webhook_endpoints
    url, events = "https://shop.example.com/hook", ["label.created"]

    created = endpoints.create(url=url, events=events)
    assert created.secret == "whsec_c2VjcmV0"
    assert "whsec_" not in repr(created)
    assert endpoints.list()[0].secret is None
    assert endpoints.retrieve("01a2ae44").delivered_at is None
    assert not endpoints.update("01a2ae44", url=url, events=events).paused
    endpoints.delete("01a2ae44")

    assert [f"{request.method} {request.url.path}" for request in requests] == [
        "POST /webhook-endpoints",
        "GET /webhook-endpoints",
        "GET /webhook-endpoints/01a2ae44",
        "PUT /webhook-endpoints/01a2ae44",
        "DELETE /webhook-endpoints/01a2ae44",
    ]
