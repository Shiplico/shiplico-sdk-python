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
