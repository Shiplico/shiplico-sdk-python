# Shiplico Python SDK

[![CI](https://github.com/Shiplico/shiplico-sdk-python/actions/workflows/ci.yml/badge.svg)](https://github.com/Shiplico/shiplico-sdk-python/actions/workflows/ci.yml)
[![License](https://img.shields.io/github/license/Shiplico/shiplico-sdk-python)](LICENSE)

The Shiplico Python library calls the API of Shiplico from an application written in Python. It covers the two parts of a delivery:

- **At the checkout**: it lists the carriers of the shop, with the delay and the price for each buyer.
- **After the payment**: it sends the orders, then reads their problems, their parcels and their tracking numbers.

It also finds the pickup points and checks the signature of the webhooks.

The API cannot create a label: a person confirms each batch in Shiplico.

## Requirements

- Python 3.10 or later.
- A Shiplico plan that includes the API: Pro, Business or Scale.

## Installation

```bash
pip install shiplico
```

## Usage

Create a key under **API keys** in Shiplico.

```python
import os

from shiplico import Shiplico

shiplico = Shiplico(
    api_key=os.environ["SHIPLICO_KEY"],  # This is the default and can be left out.
)

order = shiplico.orders.send(
    "1001",
    {
        "reference": "CMD-1001",
        "deliveryMode": "Express",
        "weight": "1.6",
        "weightUnit": "kg",
        "recipient": {
            "name": "Alix Exemple",
            "line1": "1 rue des Essais",
            "postalCode": "76600",
            "city": "Le Havre",
            "country": "FR",
            "email": "client@example.com",
        },
    },
)

for problem in order.problems:
    print(f"{problem.field}: {problem.action}")
```

Keep the key on your server. It opens the whole shop, so it must never be in a web page or in a mobile application.

The [examples](examples) folder has complete files.

## Checkout

The merchant chooses the delivery modes, their countries and their prices under **Delivery modes** in Shiplico. Your checkout shows the ones that go to the buyer. The weight is in grams, and the amounts are in cents.

```python
for mode in shiplico.delivery_modes.list():
    price = mode.price_for(country="CH", postal_code="8001", weight=800, goods=4500)
    if price is not None:
        # "Express delivery", "DHL Express", "1 to 2 working days", 2990
        print(mode.name, mode.carrier_name, mode.description, price)
```

`price_for()` gives `None` when the mode does not go to the country, or when the cart is too heavy. The price is 0 when the goods reach the amount of the free delivery. The postal code tells the French overseas territories apart, because each one has its own prices. Show only the modes in the currency of the cart.

Keep a copy of the list, so the checkout does not wait for the API. The [webhook](#webhooks) `delivery_modes.updated` tells you when to read it again. When the buyer pays, send the `name` of the mode in the field `deliveryMode` of the order: Shiplico then knows the carrier and the service of the label.

The price does not include the customs duties of the destination country.

## Orders

`send()` creates the order, or updates it if it exists. The first argument is the identifier of the order in your shop, without a slash. You can send the same order twice: the second call changes nothing.

```python
order = shiplico.orders.retrieve("1001")
```

An order that is in a batch, has a label or is excluded cannot change: `send()` raises a `ConflictError`.

### Pickup points

When the buyer chose a service with a pickup point, find the points near their address. The weight is in grams.

```python
points = shiplico.pickup_points.list(
    delivery_mode="Pickup point",
    country="FR",
    postal_code="76600",
    weight=1600,
)

shiplico.orders.send(
    "1001",
    {**order, "pickupPoint": points[0].id, "pickupNetwork": points[0].network},
)
```

The delivery mode is the one of your shop. A delivery rule in Shiplico must link it to a service with a pickup point. Some carriers do not give the position of the points.

### Customs

A parcel that leaves the European Union needs a customs declaration. Send the articles of the order, and Shiplico makes the declaration. The prices are in cents, without the taxes. The weight is the one of one unit, in grams.

```python
shiplico.orders.send(
    "1002",
    {
        "reference": "CMD-1002",
        "recipient": {"country": "CH"},  # and the rest of the address
        "currency": "EUR",
        "shippingPrice": 1290,
        "articles": [
            {
                "name": "Soap",
                "quantity": 2,
                "unitPrice": 650,
                "reference": "SOAP",
                "weight": 100,
                "hsCode": "340111",
                "origin": "FR",
            },
        ],
    },
)
```

`hsCode` and `origin` are optional. When they are missing, the merchant fills them in once for each `reference`. Shiplico does not keep the articles of the other orders.

## Parcels

```python
for parcel in shiplico.parcels.list(status="labelled", labelled_after="2027-01-01"):
    print(parcel.order, parcel.tracking_number)
```

When `parcel.simulated` is `True`, the label is a specimen: do not send its number to the buyer.

## Lists

A `for` goes through all the pages and asks for them one by one. To read one page only, use its items:

```python
page = shiplico.orders.list(status="blocked", page=2, items_per_page=100)

print(page.total_items, page.items)
```

## Webhooks

Add an address under **Webhooks** in Shiplico, or with the API. The secret is given only once:

```python
endpoint = shiplico.webhook_endpoints.create(url="https://www.my-shop.com/shiplico", events=["label.created"])
save(endpoint.secret)
```

On the page that receives the messages, check the signature before you trust the content. Give the body exactly as you received it. With Flask:

```python
from shiplico import SignatureVerificationError, construct_event


@app.post("/shiplico")
def receive():
    try:
        event = construct_event(request.get_data(), request.headers, secret)
    except SignatureVerificationError:
        return "", 401

    if event.type == "label.created":
        print(event.data["trackingNumber"])
    return "", 204
```

The same message can arrive twice. Its `event.id` stays the same, so save it and ignore the second one.

## Handling errors

Every error extends `ShiplicoError`.

| Error | Cause |
| --- | --- |
| `InvalidRequestError` | A field is unknown, too long or badly written. `violations` names the fields |
| `AuthenticationError` | The key is missing, unknown or revoked |
| `PermissionDeniedError` | The plan of the shop does not include the API |
| `NotFoundError` | The shop has no such order, parcel or address |
| `ConflictError` | The order cannot change any more, or the shop has too many webhook addresses |
| `RateLimitError` | The shop made more than 600 calls in one minute. `retry_after` gives the seconds to wait |
| `APIError` | Another error of the API. It is also the parent of the errors above |
| `APIConnectionError` | The API did not answer |
| `SignatureVerificationError` | A webhook does not come from Shiplico, or it is too old |

## Configuration

```python
shiplico = Shiplico(
    locale="fr",
    max_retries=3,
    http_client=httpx.Client(timeout=10, proxy="http://localhost:8080"),
)
```

- `locale` is the language of the problems: `en` or `fr`.
- `max_retries` is the number of new attempts after a network failure, an error of the server or a 429 answer that asks for 10 seconds at most. The default is 2. The creation of a webhook address is not sent again after a failure, because it could make a duplicate.
- `http_client` is your own [httpx](https://www.python-httpx.org/) client. The default waits for 30 seconds at most.

## Types

The library has type annotations, and mypy checks them. The fields that you send keep the names of the API, such as `deliveryMode`. The objects that you read have Python names, such as `tracking_number`.

## Documentation

The documentation of Shiplico describes each field of the API and each event of the webhooks, on the pages **API** and **Webhooks**.

## Development

```bash
python -m venv .venv
. .venv/bin/activate
pip install --editable . mypy pytest ruff
pytest
mypy
ruff check .
ruff format .
```

To run the examples, put your key in `SHIPLICO_KEY`.

### Release

The commits follow [Conventional Commits](https://www.conventionalcommits.org/). To publish a version, merge `main` into `stable`:

```bash
git switch stable
git merge main
git push
```

GitHub runs the tests, then chooses the number from the commits: `fix` changes `0.0.1`, `feat` changes `0.1.0`, and `feat!` changes `1.0.0`. It writes the changelog, creates the release and publishes the package on PyPI.

## License

The library is available under the [MIT License](LICENSE).
