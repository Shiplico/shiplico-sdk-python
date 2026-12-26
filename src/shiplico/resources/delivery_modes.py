from __future__ import annotations

import builtins
from dataclasses import dataclass
from typing import Any

from .._api_client import APIClient

_TERRITORIES = {
    "97133": "BL",
    "97150": "MF",
    "971": "GP",
    "972": "MQ",
    "973": "GF",
    "974": "RE",
    "975": "PM",
    "976": "YT",
    "986": "WF",
    "987": "PF",
    "988": "NC",
}


@dataclass(frozen=True)
class DeliveryPrice:
    country: str
    max_weight: int
    """In grams."""
    amount: int
    """What the buyer pays, in cents."""


@dataclass(frozen=True)
class DeliveryMode:
    """A way to deliver that the merchant offers at the checkout."""

    id: str
    name: str
    """Send it in the "deliveryMode" of the order."""
    description: str | None
    """The delay, or another text for the buyer."""
    carrier: str
    carrier_name: str
    """The name of the carrier to show to the buyer."""
    service: str
    currency: str
    free_from: int | None
    """The delivery is free from this amount of goods, in cents."""
    prices: tuple[DeliveryPrice, ...]

    def price_for(
        self, *, country: str, weight: float, goods: int | None = None, postal_code: str | None = None
    ) -> int | None:
        """Gives what the buyer pays, in cents.

        It is None when the mode does not go to this country, or when the cart is too heavy.
        The ``weight`` is in grams. ``goods`` is the amount of the goods, in cents: without it, the
        delivery is never free. The ``postal_code`` tells the French overseas territories apart when
        the country is France.
        """
        destination = _territory(country.upper(), postal_code or "")
        rows = [row for row in self.prices if row.country == destination and weight <= row.max_weight]
        if not rows:
            return None
        if self.free_from is not None and goods is not None and goods >= self.free_from:
            return 0
        return min(rows, key=lambda row: row.max_weight).amount


class DeliveryModes:
    def __init__(self, api: APIClient) -> None:
        self._api = api

    def list(self) -> builtins.list[DeliveryMode]:
        """Gives the modes that the merchant offers at the checkout.

        Keep a copy of them, and read them again when the event "delivery_modes.updated" arrives.
        """
        return self._api.page("/delivery-modes", _delivery_mode, {}).items


def _territory(country: str, postal_code: str) -> str:
    """A buyer can choose the country France for an overseas territory, which has its own prices."""
    if country != "FR":
        return country
    code = postal_code.replace(" ", "")
    return _TERRITORIES.get(code) or _TERRITORIES.get(code[:3]) or country


def _delivery_mode(data: dict[str, Any]) -> DeliveryMode:
    return DeliveryMode(
        id=data["id"],
        name=data["name"],
        description=data.get("description"),
        carrier=data["carrier"],
        carrier_name=data["carrierName"],
        service=data["service"],
        currency=data["currency"],
        free_from=data.get("freeFrom"),
        prices=tuple(
            DeliveryPrice(row["country"], row["maxWeight"], row["amount"]) for row in data["prices"]
        ),
    )
