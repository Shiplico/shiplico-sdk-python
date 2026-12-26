from __future__ import annotations

from urllib.parse import unquote

import httpx

from .conftest import MakeClient

PARCEL = {
    "reference": "K7M2PQ9XWA",
    "order": "/orders/order%201001",
    "status": "labelled",
    "carrier": "ups",
    "carrierName": "UPS",
    "service": "ups_standard",
    "weight": 1600,
    "trackingNumber": "1Z999AA10123456784",
    "isReturn": False,
    "simulated": True,
    "labelledAt": "2027-01-15T10:30:00+01:00",
}


def test_it_retrieves_a_parcel(client: MakeClient, requests: list[httpx.Request]) -> None:
    parcel = client(httpx.Response(200, json=PARCEL)).parcels.retrieve("K7M2PQ9XWA")

    assert str(requests[0].url) == "https://api.example.com/parcels/K7M2PQ9XWA"
    assert parcel.order == "order 1001"
    assert parcel.carrier_name == "UPS"
    assert parcel.tracking_number == "1Z999AA10123456784"
    assert parcel.tracking_page is None
    assert parcel.simulated
    assert parcel.labelled_at and parcel.labelled_at.year == 2027


def test_it_filters_the_parcels(client: MakeClient, requests: list[httpx.Request]) -> None:
    shiplico = client(httpx.Response(200, json={"totalItems": 1, "member": [PARCEL]}))

    assert len([*shiplico.parcels.list(status="labelled", labelled_after="2027-01-01")]) == 1
    assert unquote(requests[0].url.query.decode()) == "status=labelled&labelledAt[after]=2027-01-01"
