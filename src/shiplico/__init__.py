"""Python library for the Shiplico API."""

from ._client import Shiplico
from ._errors import (
    APIConnectionError,
    APIError,
    AuthenticationError,
    ConflictError,
    InvalidRequestError,
    NotFoundError,
    PermissionDeniedError,
    RateLimitError,
    ShiplicoError,
    SignatureVerificationError,
    Violation,
)
from ._page import Page
from ._version import __version__
from ._webhooks import WebhookEvent, construct_event
from .resources.delivery_modes import DeliveryMode, DeliveryPrice
from .resources.orders import ArticleParams, Order, OrderParams, Problem, RecipientParams
from .resources.parcels import Parcel
from .resources.pickup_points import PickupPoint
from .resources.webhook_endpoints import WebhookEndpoint

__all__ = [
    "APIConnectionError",
    "APIError",
    "ArticleParams",
    "AuthenticationError",
    "ConflictError",
    "DeliveryMode",
    "DeliveryPrice",
    "InvalidRequestError",
    "NotFoundError",
    "Order",
    "OrderParams",
    "Page",
    "Parcel",
    "PermissionDeniedError",
    "PickupPoint",
    "Problem",
    "RateLimitError",
    "RecipientParams",
    "Shiplico",
    "ShiplicoError",
    "SignatureVerificationError",
    "Violation",
    "WebhookEndpoint",
    "WebhookEvent",
    "__version__",
    "construct_event",
]
