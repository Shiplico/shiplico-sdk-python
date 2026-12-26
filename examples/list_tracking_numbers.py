"""Shows the tracking numbers of the last seven days: python examples/list_tracking_numbers.py"""

from datetime import date, timedelta

from shiplico import Shiplico

shiplico = Shiplico()
last_week = date.today() - timedelta(days=7)

for parcel in shiplico.parcels.list(status="labelled", labelled_after=last_week.isoformat()):
    print(parcel.order, parcel.carrier_name, parcel.tracking_number, "(specimen)" if parcel.simulated else "")
