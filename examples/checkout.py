"""Shows what a buyer can choose at the checkout: python examples/checkout.py CH 800 4500"""

import sys

from shiplico import Shiplico

country, weight, goods = sys.argv[1:] or ("FR", "800", "4500")

with Shiplico() as shiplico:
    for mode in shiplico.delivery_modes.list():
        price = mode.price_for(country=country, weight=float(weight), goods=int(goods))
        if price is not None:
            print(mode.name, mode.carrier_name, mode.description or "", price / 100, mode.currency)
