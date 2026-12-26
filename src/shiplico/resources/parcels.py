from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any
from urllib.parse import quote

from .._api_client import APIClient, date, identifier
from .._page import Page


@dataclass(frozen=True)
class Parcel:
    """A parcel and its tracking number."""

    reference: str
    order: str
    """The identifier of the order in the shop."""
    status: str
    """draft, requested, labelled, refused, uncertain or cancelled."""
    carrier: str
    carrier_name: str
    """The name to show to the buyer."""
    service: str
    weight: int
    """In grams."""
    tracking_number: str | None
    tracking_url: str | None
    """The page of the carrier."""
    tracking_page: str | None
    """The page of the shop for the buyer, when the shop has one."""
    is_return: bool
    """The buyer sends this parcel back to the shop."""
    simulated: bool
    """The label is a specimen: do not send its number to the buyer."""
    labelled_at: datetime | None


class Parcels:
    def __init__(self, api: APIClient) -> None:
        self._api = api

    def retrieve(self, reference: str) -> Parcel:
        return _parcel(self._api.request("GET", f"/parcels/{quote(reference, safe='')}"))

    def list(
        self,
        *,
        status: str | None = None,
        tracking_number: str | None = None,
        labelled_after: str | None = None,
        labelled_before: str | None = None,
        page: int | None = None,
        items_per_page: int | None = None,
    ) -> Page[Parcel]:
        """The dates are texts such as "2027-01-01"."""
        query = {
            "status": status,
            "trackingNumber": tracking_number,
            "labelledAt[after]": labelled_after,
            "labelledAt[before]": labelled_before,
            "page": page,
            "itemsPerPage": items_per_page,
        }
        return self._api.page("/parcels", _parcel, query)


def _parcel(data: dict[str, Any]) -> Parcel:
    return Parcel(
        reference=data["reference"],
        order=identifier(data["order"]),
        status=data["status"],
        carrier=data["carrier"],
        carrier_name=data["carrierName"],
        service=data["service"],
        weight=data["weight"],
        tracking_number=data.get("trackingNumber"),
        tracking_url=data.get("trackingUrl"),
        tracking_page=data.get("trackingPage"),
        is_return=data["isReturn"],
        simulated=data["simulated"],
        labelled_at=date(data.get("labelledAt")),
    )
