from __future__ import annotations

import json
from datetime import datetime, timezone

import httpx

from shiplico import OrderParams

from .conftest import ORDER, MakeClient


def test_it_sends_an_order(client: MakeClient, requests: list[httpx.Request]) -> None:
    shiplico = client(httpx.Response(201, json=ORDER), locale="fr")

    params: OrderParams = {
        "reference": "CMD-1001",
        "recipient": {"city": "Orléans"},
        "articles": [{"name": "Soap", "quantity": 2, "unitPrice": 650}],
        "currency": "EUR",
        "shippingPrice": 1290,
    }
    order = shiplico.orders.send("order 1001", params)

    request = requests[0]
    assert request.method == "PUT"
    assert str(request.url) == "https://api.example.com/orders/order%201001"
    assert request.headers["Authorization"] == "Bearer shiplico_test"
    assert request.headers["Content-Type"] == "application/ld+json"
    assert request.headers["Accept-Language"] == "fr"
    assert request.headers["User-Agent"].startswith("shiplico-sdk-python/")
    assert json.loads(request.content) == params

    assert order.status == "blocked"
    assert order.parcels == ["K7M2PQ9XWA"]
    assert order.problems[0].code == "phone_missing"
    assert order.placed_at == datetime(2027, 1, 15, 9, 30, tzinfo=timezone.utc)


def test_it_retrieves_an_order(client: MakeClient, requests: list[httpx.Request]) -> None:
    assert client(httpx.Response(200, json=ORDER)).orders.retrieve("1001").id == "1001"
    assert requests[0].method == "GET"
    assert "Content-Type" not in requests[0].headers


def test_a_list_goes_through_all_the_pages(client: MakeClient, requests: list[httpx.Request]) -> None:
    next_path = "/orders?status=blocked&itemsPerPage=1&page=2"
    page = client(
        httpx.Response(200, json={"totalItems": 2, "member": [ORDER], "view": {"next": next_path}}),
        httpx.Response(200, json={"totalItems": 2, "member": [{**ORDER, "id": "1002"}], "view": {}}),
    ).orders.list(status="blocked", items_per_page=1)

    assert page.total_items == 2
    assert len(page.items) == 1
    assert [order.id for order in page] == ["1001", "1002"]
    assert [str(request.url) for request in requests] == [
        "https://api.example.com/orders?status=blocked&itemsPerPage=1",
        f"https://api.example.com{next_path}",
    ]
