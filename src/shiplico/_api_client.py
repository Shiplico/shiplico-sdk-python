from __future__ import annotations

import time
from collections.abc import Callable, Mapping
from datetime import datetime
from typing import Any, TypeVar
from urllib.parse import unquote

import httpx

from ._errors import APIConnectionError, APIError
from ._page import Page
from ._version import __version__

T = TypeVar("T")

MAX_DELAY = 10
"""A web page cannot wait longer than this for the API, in seconds."""


class APIClient:
    """Sends the calls, and tries again when a second call is safe."""

    def __init__(
        self,
        api_key: str,
        base_url: str,
        locale: str | None,
        max_retries: int,
        http_client: httpx.Client,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._max_retries = max_retries
        self._http = http_client
        self._headers = {
            "Accept": "application/ld+json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": f"shiplico-sdk-python/{__version__}",
        }
        if locale:
            self._headers["Accept-Language"] = locale

    def request(
        self,
        method: str,
        path: str,
        *,
        body: Mapping[str, Any] | None = None,
        query: Mapping[str, Any] | None = None,
    ) -> Any:
        headers = self._headers if body is None else {**self._headers, "Content-Type": "application/ld+json"}
        attempt = 0
        while True:
            status: int | None = None
            error: APIError | APIConnectionError
            try:
                response = self._http.request(
                    method, self._base_url + path, headers=headers, json=body, params=query
                )
            except httpx.TransportError as cause:
                error = APIConnectionError(f"The API cannot be reached: {cause}")
                error.__cause__ = cause
            else:
                if response.is_success:
                    return response.json() if response.content else None
                status = response.status_code
                error = APIError.from_response(status, response.text, _seconds(response))

            delay = _retry_delay(method, status, error, attempt) if attempt < self._max_retries else None
            if delay is None:
                raise error
            time.sleep(delay)
            attempt += 1

    def page(
        self, path: str, map_item: Callable[[dict[str, Any]], T], query: Mapping[str, Any] | None = None
    ) -> Page[T]:
        query = {name: value for name, value in (query or {}).items() if value is not None}
        answer = self.request("GET", path, query=query or None)
        next_path = answer.get("view", {}).get("next")

        return Page(
            [map_item(item) for item in answer["member"]],
            answer["totalItems"],
            (lambda: self.page(next_path, map_item)) if next_path else None,
        )


def identifier(path: str) -> str:
    """The API links its resources by their address, such as "/orders/1001"."""
    return unquote(path.rpartition("/")[2])


def date(value: str | None) -> datetime | None:
    return datetime.fromisoformat(value) if value else None


def _retry_delay(method: str, status: int | None, error: Exception, attempt: int) -> float | None:
    """The seconds to wait before another attempt, or None when it is useless or not safe."""
    if isinstance(error, APIError) and status == 429:
        delay = 1 if error.retry_after is None else error.retry_after
        return delay if delay <= MAX_DELAY else None

    # A creation can succeed without an answer, so a second one would make a duplicate.
    is_safe = method != "POST" and (status is None or status >= 500)
    return 0.5 * 2**attempt if is_safe else None


def _seconds(response: httpx.Response) -> int | None:
    value = response.headers.get("Retry-After", "")
    return int(value) if value.isdecimal() else None
