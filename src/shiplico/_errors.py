from __future__ import annotations

import json
from dataclasses import dataclass


class ShiplicoError(Exception):
    """Every error of this library."""


class APIConnectionError(ShiplicoError):
    """The API did not answer. For a call that writes, the API may have done the work."""


class SignatureVerificationError(ShiplicoError):
    """The message does not come from Shiplico, or it is too old."""


@dataclass(frozen=True)
class Violation:
    """A field that the API refuses."""

    property_path: str
    message: str


class APIError(ShiplicoError):
    """The API refused the call."""

    def __init__(
        self, message: str, status: int, violations: list[Violation], retry_after: int | None = None
    ) -> None:
        super().__init__(message)
        self.status = status
        self.violations = violations
        """The fields to correct."""
        self.retry_after = retry_after
        """The seconds to wait before the next call."""

    @staticmethod
    def from_response(status: int, body: str, retry_after: int | None) -> APIError:
        # The answer to a wrong key is a text, and a proxy answers with HTML.
        try:
            error = json.loads(body)
        except ValueError:
            error = None
        if not isinstance(error, dict):
            error = {}

        return _ERRORS.get(status, APIError)(
            error.get("detail") or f"The API answered with the status {status}.",
            status,
            [Violation(item["propertyPath"], item["message"]) for item in error.get("violations", [])],
            retry_after,
        )


class InvalidRequestError(APIError):
    """A field is unknown, too long or badly written. See the violations."""


class AuthenticationError(APIError):
    """The key is missing, unknown or revoked."""


class PermissionDeniedError(APIError):
    """The plan of the shop does not include the API."""


class NotFoundError(APIError):
    """The shop has no such order, parcel or address."""


class ConflictError(APIError):
    """The order is in a batch, has a label or is excluded, or the shop has too many webhook addresses."""


class RateLimitError(APIError):
    """The shop made too many calls. Wait for the number of seconds given by ``retry_after``."""


_ERRORS: dict[int, type[APIError]] = {
    400: InvalidRequestError,
    401: AuthenticationError,
    403: PermissionDeniedError,
    404: NotFoundError,
    406: InvalidRequestError,
    409: ConflictError,
    415: InvalidRequestError,
    422: InvalidRequestError,
    429: RateLimitError,
}
