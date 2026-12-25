"""Sends an order, then shows what to correct: python examples/send_order.py"""

from shiplico import Shiplico

shiplico = Shiplico()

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

print(f"{order.reference}: {order.status}")
for problem in order.problems:
    print(f"- {problem.field}: {problem.action}")
