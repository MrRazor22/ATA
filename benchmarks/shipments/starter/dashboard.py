from dataclasses import dataclass


@dataclass(frozen=True)
class FedExMessage:
    tracking: str
    status: str | None = None
    eta: str | None = None


class Dashboard:
    def __init__(self):
        self._shipments = {}

    def accept(self, message):
        if not isinstance(message, FedExMessage):
            raise TypeError("unsupported carrier message")
        previous = self._shipments.get(message.tracking, {})
        shipment = {
            "status": message.status if message.status is not None else previous.get("status"),
            "eta": message.eta if message.eta is not None else previous.get("eta"),
        }
        self._shipments[message.tracking] = shipment
        return shipment.copy()

    def lookup(self, tracking):
        shipment = self._shipments.get(tracking)
        return None if shipment is None else shipment.copy()
