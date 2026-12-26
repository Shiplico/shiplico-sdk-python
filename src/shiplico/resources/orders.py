from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Literal, TypedDict
from urllib.parse import quote

from .._api_client import APIClient, identifier
from .._page import Page


class RecipientParams(TypedDict, total=False):
    name: str | None
    company: str | None
    line1: str | None
    line2: str | None
    postalCode: str | None
    city: str | None
    state: str | None
    country: str | None
    phone: str | None
    email: str | None


class _RequiredArticleParams(TypedDict):
    name: str


class ArticleParams(_RequiredArticleParams, total=False):
    """An article of a parcel that needs a customs declaration.

    The price is in cents, without the taxes. The weight is the one of one unit, in grams.
    """

    quantity: int
    unitPrice: int
    reference: str | None
    weight: int | None
    hsCode: str | None
    origin: str | None


class _RequiredOrderParams(TypedDict):
    reference: str


class OrderParams(_RequiredOrderParams, total=False):
    """An order as the shop knows it. The names are the ones of the API."""

    deliveryMode: str
    weight: str | None
    weightUnit: Literal["kg", "g", "lb", "oz"] | None
    pickupPoint: str | None
    pickupNetwork: str | None
    trackingNumber: str | None
    placedAt: str | None
    recipient: RecipientParams
    articles: list[ArticleParams]
    currency: str | None
    shippingPrice: int | None


@dataclass(frozen=True)
class Problem:
    """What stops an order. The code never changes. The texts follow the locale of the client."""

    code: str
    field: str
    expected: str
    action: str
    blocking: bool


@dataclass(frozen=True)
class Order:
    """An order of the shop. The API never returns the address of the buyer."""

    id: str
    """The identifier of the order in the shop."""
    reference: str
    status: str
    """pending, ready, blocked, processing, labelled or excluded."""
    problems: list[Problem]
    parcels: list[str]
    """The references of the parcels."""
    placed_at: datetime
    imported_at: datetime


class Orders:
    def __init__(self, api: APIClient) -> None:
        self._api = api

    def send(self, id: str, order: OrderParams) -> Order:
        """Creates the order, or updates it if it exists. Sending the same order twice changes nothing.

        The ``id`` is the identifier of the order in the shop, without a slash.
        """
        return _order(self._api.request("PUT", f"/orders/{quote(id, safe='')}", body=order))

    def retrieve(self, id: str) -> Order:
        return _order(self._api.request("GET", f"/orders/{quote(id, safe='')}"))

    def list(
        self,
        *,
        status: str | None = None,
        reference: str | None = None,
        page: int | None = None,
        items_per_page: int | None = None,
    ) -> Page[Order]:
        query = {"status": status, "reference": reference, "page": page, "itemsPerPage": items_per_page}
        return self._api.page("/orders", _order, query)


def _order(data: dict[str, Any]) -> Order:
    return Order(
        id=data["id"],
        reference=data["reference"],
        status=data["status"],
        problems=[
            Problem(item["code"], item["field"], item["expected"], item["action"], item["blocking"])
            for item in data["problems"]
        ],
        parcels=[identifier(path) for path in data["parcels"]],
        placed_at=datetime.fromisoformat(data["placedAt"]),
        imported_at=datetime.fromisoformat(data["importedAt"]),
    )
