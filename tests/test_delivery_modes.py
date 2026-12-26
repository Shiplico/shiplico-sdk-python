from __future__ import annotations

from typing import Any

import httpx
import pytest

from .conftest import MakeClient

MODE: dict[str, Any] = {
    "id": "01a2b37d-e983-759f-9665-cf30719afbec",
    "name": "Express delivery",
    "description": "1 working day",
    "carrier": "ups",
    "carrierName": "UPS",
    "service": "ups_standard",
    "currency": "EUR",
    "freeFrom": 6000,
    "prices": [
        {"country": "FR", "maxWeight": 30000, "amount": 1990},
        {"country": "FR", "maxWeight": 1000, "amount": 990},
        {"country": "RE", "maxWeight": 1000, "amount": 2490},
    ],
}


def test_it_lists_the_delivery_modes(client: MakeClient, requests: list[httpx.Request]) -> None:
    simple = {key: value for key, value in MODE.items() if key not in ("description", "freeFrom")}
    shiplico = client(httpx.Response(200, json={"totalItems": 2, "member": [MODE, simple]}))

    modes = shiplico.delivery_modes.list()

    assert [(m.name, m.carrier_name, m.description, m.free_from) for m in modes] == [
        ("Express delivery", "UPS", "1 working day", 6000),
        ("Express delivery", "UPS", None, None),
    ]
    assert str(requests[0].url) == "https://api.example.com/delivery-modes"


@pytest.mark.parametrize(
    ("cart", "price"),
    [
        ({"country": "FR", "weight": 1000, "goods": 5999}, 990),
        ({"country": "fr", "weight": 1000.5}, 1990),
        ({"country": "FR", "weight": 30001}, None),
        ({"country": "CH", "weight": 100, "goods": 9000}, None),
        ({"country": "FR", "weight": 100, "goods": 6000}, 0),
        ({"country": "FR", "weight": 100, "postal_code": "97400"}, 2490),
        ({"country": "FR", "weight": 100, "postal_code": "97133"}, None),
    ],
)
def test_it_gives_the_price_of_a_cart(client: MakeClient, cart: dict[str, Any], price: int | None) -> None:
    mode = client(httpx.Response(200, json={"totalItems": 1, "member": [MODE]})).delivery_modes.list()[0]

    assert mode.price_for(**cart) == price
