# Shiplico Python library

[![CI](https://github.com/Shiplico/shiplico-python/actions/workflows/ci.yml/badge.svg)](https://github.com/Shiplico/shiplico-python/actions/workflows/ci.yml)
[![License](https://img.shields.io/github/license/Shiplico/shiplico-python)](LICENSE)

The Shiplico Python library calls the API of Shiplico from an application written in Python. It sends the orders of a shop, then reads their problems, their parcels and their tracking numbers. It also checks the signature of the webhooks.

The API cannot create a label: a person confirms each batch in Shiplico.

## Requirements

- Python 3.10 or later.
- A Shiplico plan that includes the API: Pro, Business or Scale.

## Installation

The library is not on PyPI yet, so install it from GitHub:

```bash
pip install git+https://github.com/Shiplico/shiplico-python@v0.1.0
```

## Usage

Create a key under **API keys** in Shiplico. The address of the API is the one of Shiplico, with `api.` in front of its name.

```python
import os

from shiplico import Shiplico

shiplico = Shiplico(
    api_key=os.environ["SHIPLICO_KEY"],  # This is the default and can be left out.
    base_url=os.environ["SHIPLICO_API"],  # This one too.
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

## Orders

`send()` creates the order, or updates it if it exists. The first argument is the identifier of the order in your shop, without a slash. You can send the same order twice: the second call changes nothing.

```python
order = shiplico.orders.retrieve("1001")
```

An order that is in a batch, has a label or is excluded cannot change: `send()` raises a `ConflictError`.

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
