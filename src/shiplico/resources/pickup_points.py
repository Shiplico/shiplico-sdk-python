from __future__ import annotations

import builtins
from dataclasses import dataclass
from typing import Any

from .._api_client import APIClient


@dataclass(frozen=True)
class PickupPoint:
    id: str
    """Send it in the "pickupPoint" of the order."""
    network: str
    """Send it in the "pickupNetwork" of the order."""
    name: str
    address: str
    postal_code: str
    city: str
    latitude: float | None
    """Some carriers do not give the position."""
    longitude: float | None


class PickupPoints:
    def __init__(self, api: APIClient) -> None:
        self._api = api

    def list(
        self,
        *,
        delivery_mode: str,
        country: str,
        postal_code: str,
        city: str | None = None,
        weight: int | None = None,
    ) -> builtins.list[PickupPoint]:
        """Finds the open points near an address, with the contract of the merchant.

        A delivery rule must link the delivery mode to a service with a pickup point.
        The weight is in grams.
        """
        query = {
            "deliveryMode": delivery_mode,
            "country": country,
            "postalCode": postal_code,
            "city": city,
            "weight": weight,
        }
        return self._api.page("/pickup-points", _pickup_point, query).items


def _pickup_point(data: dict[str, Any]) -> PickupPoint:
    return PickupPoint(
        id=data["id"],
        network=data["network"],
        name=data["name"],
        address=data["address"],
        postal_code=data["postalCode"],
        city=data["city"],
        latitude=data.get("latitude"),
        longitude=data.get("longitude"),
    )
