from __future__ import annotations

import httpx

from .conftest import MakeClient


def test_it_finds_the_pickup_points(client: MakeClient, requests: list[httpx.Request]) -> None:
    point = {
        "id": "012345",
        "network": "mondial_relay",
        "name": "Tabac du Port",
        "address": "3 Quai",
        "postalCode": "76600",
        "city": "Le Havre",
        "latitude": 49.4938,
    }
    shiplico = client(httpx.Response(200, json={"totalItems": 1, "member": [point]}))

    points = shiplico.pickup_points.list(
        delivery_mode="Pickup", country="FR", postal_code="76600", weight=1600
    )

    assert [(p.id, p.network, p.latitude, p.longitude) for p in points] == [
        ("012345", "mondial_relay", 49.4938, None)
    ]
    assert requests[0].url.query == b"deliveryMode=Pickup&country=FR&postalCode=76600&weight=1600"
