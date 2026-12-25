from __future__ import annotations

import httpx
import pytest

import shiplico
from shiplico import APIConnectionError, APIError, Shiplico

from .conftest import ORDER, MakeClient


@pytest.mark.parametrize(
    ("status", "error"),
    [
        (400, shiplico.InvalidRequestError),
        (401, shiplico.AuthenticationError),
        (403, shiplico.PermissionDeniedError),
        (404, shiplico.NotFoundError),
        (409, shiplico.ConflictError),
        (422, shiplico.InvalidRequestError),
        (429, shiplico.RateLimitError),
        (418, shiplico.APIError),
    ],
)
def test_each_status_has_its_error(client: MakeClient, status: int, error: type[APIError]) -> None:
    answer = httpx.Response(status, json={"detail": "Because."}, headers={"Retry-After": "60"})

    with pytest.raises(error, match="Because.") as info:
        client(answer).orders.retrieve("1001")

    assert type(info.value) is error
    assert info.value.status == status


def test_a_refused_field_is_named(client: MakeClient) -> None:
    violation = {"propertyPath": "reference", "message": "This value should not be blank.", "code": "c1"}

    with pytest.raises(shiplico.InvalidRequestError) as info:
        client(httpx.Response(422, json={"violations": [violation]})).orders.send("1", {"reference": ""})

    assert info.value.violations == [shiplico.Violation("reference", "This value should not be blank.")]


def test_an_error_can_be_a_text(client: MakeClient) -> None:
    with pytest.raises(shiplico.AuthenticationError, match="The API answered with the status 401."):
        client(httpx.Response(401, text="Not privileged to request the resource.")).orders.list()


def test_it_tries_again_after_a_failure(
    client: MakeClient, requests: list[httpx.Request], delays: list[float]
) -> None:
    answers = [httpx.ConnectError("refused"), httpx.Response(503), httpx.Response(200, json=ORDER)]

    assert client(*answers).orders.send("1001", {"reference": "CMD-1001"}).id == "1001"
    assert len(requests) == 3
    assert delays == [0.5, 1.0]


def test_it_stops_after_the_last_attempt(client: MakeClient) -> None:
    with pytest.raises(APIConnectionError, match="refused"):
        client(*[httpx.ConnectError("refused")] * 3).orders.retrieve("1001")


def test_a_creation_is_not_sent_twice(client: MakeClient, requests: list[httpx.Request]) -> None:
    with pytest.raises(APIError):
        client(httpx.Response(500)).webhook_endpoints.create(url="https://a.example.com", events=[])

    assert len(requests) == 1


def test_it_waits_for_the_time_that_the_api_asks(client: MakeClient, delays: list[float]) -> None:
    answer = httpx.Response(429, headers={"Retry-After": "3"})

    client(answer, httpx.Response(200, json=ORDER)).orders.retrieve("1001")

    assert delays == [3]


def test_it_does_not_hold_a_page_for_a_long_time(client: MakeClient, delays: list[float]) -> None:
    with pytest.raises(shiplico.RateLimitError) as info:
        client(httpx.Response(429, headers={"Retry-After": "42"})).orders.retrieve("1001")

    assert info.value.retry_after == 42
    assert delays == []


def test_the_key_can_come_from_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SHIPLICO_KEY", raising=False)
    with pytest.raises(shiplico.ShiplicoError, match="SHIPLICO_KEY"):
        Shiplico()

    monkeypatch.setenv("SHIPLICO_KEY", "shiplico_test")
    monkeypatch.setenv("SHIPLICO_API", "https://api.example.com")
    with Shiplico() as client:
        assert client.orders
