from __future__ import annotations

import os
from types import TracebackType

import httpx

from ._api_client import APIClient
from ._errors import ShiplicoError
from .resources.orders import Orders
from .resources.parcels import Parcels
from .resources.webhook_endpoints import WebhookEndpoints


class Shiplico:
    """Calls the API of Shiplico for one shop.

    ``api_key`` is the key of the shop. The default is the environment variable SHIPLICO_KEY.
    ``base_url`` is the address of Shiplico, with "api." in front of its name. The default is SHIPLICO_API.
    ``locale`` is the language of the problems: "en" or "fr".
    ``max_retries`` is the number of new attempts after a failure.
    ``http_client`` is your own httpx client, to set a timeout or a proxy.
    """

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        *,
        locale: str | None = None,
        max_retries: int = 2,
        http_client: httpx.Client | None = None,
    ) -> None:
        api_key = api_key or os.environ.get("SHIPLICO_KEY")
        base_url = base_url or os.environ.get("SHIPLICO_API")
        if not api_key or not base_url:
            raise ShiplicoError("Give api_key and base_url, or set SHIPLICO_KEY and SHIPLICO_API.")

        self._http = http_client or httpx.Client(timeout=30)
        api = APIClient(api_key, base_url, locale, max_retries, self._http)
        self.orders = Orders(api)
        self.parcels = Parcels(api)
        self.webhook_endpoints = WebhookEndpoints(api)

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> Shiplico:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.close()
