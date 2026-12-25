from __future__ import annotations

import builtins
from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from urllib.parse import quote

from .._api_client import APIClient, date


@dataclass(frozen=True)
class WebhookEndpoint:
    """An address of your server that receives the events of the shop."""

    id: str
    url: str
    events: list[str]
    paused: bool
    """Shiplico stops after several failed attempts."""
    delivered_at: datetime | None
    failed_at: datetime | None
    secret: str | None = field(repr=False)
    """Checks the signature of the messages. Only the answer to the creation contains it."""


class WebhookEndpoints:
    def __init__(self, api: APIClient) -> None:
        self._api = api

    def create(self, *, url: str, events: Sequence[str]) -> WebhookEndpoint:
        """The answer holds the secret. The API does not give it again."""
        body = {"url": url, "events": [*events]}
        return _endpoint(self._api.request("POST", "/webhook-endpoints", body=body))

    def retrieve(self, id: str) -> WebhookEndpoint:
        return _endpoint(self._api.request("GET", f"/webhook-endpoints/{quote(id, safe='')}"))

    def update(self, id: str, *, url: str, events: Sequence[str]) -> WebhookEndpoint:
        """Replaces the address and its events. A paused address starts again."""
        body = {"url": url, "events": [*events]}
        return _endpoint(self._api.request("PUT", f"/webhook-endpoints/{quote(id, safe='')}", body=body))

    def delete(self, id: str) -> None:
        self._api.request("DELETE", f"/webhook-endpoints/{quote(id, safe='')}")

    def list(self) -> builtins.list[WebhookEndpoint]:
        return self._api.page("/webhook-endpoints", _endpoint).items


def _endpoint(data: dict[str, Any]) -> WebhookEndpoint:
    return WebhookEndpoint(
        id=data["id"],
        url=data["url"],
        events=data["events"],
        paused=data["paused"],
        delivered_at=date(data.get("deliveredAt")),
        failed_at=date(data.get("failedAt")),
        secret=data.get("secret"),
    )
