from dataclasses import dataclass


@dataclass(frozen=True)
class FedExMessage:
    tracking: str
    status: str | None = None
    eta: str | None = None


@dataclass(frozen=True)
class DhlMessage:
    parcel_id: str
    state: str | None
    arrival: str | None


class Dashboard:
    def __init__(self):
        self._shipments = {}

    def accept(self, message):
        return self._accept_into(self._shipments, message)

    def accept_batch(self, messages):
        staged = self._shipments.copy()
        results = []
        for message in messages:
            results.append(self._accept_into(staged, message))
        self._shipments = staged
        return results

    @staticmethod
    def _accept_into(shipments, message):
        if isinstance(message, FedExMessage):
            tracking = message.tracking
            previous = shipments.get(tracking, {})
            shipment = {
                "status": message.status if message.status is not None else previous.get("status"),
                "eta": message.eta if message.eta is not None else previous.get("eta"),
            }
        elif isinstance(message, DhlMessage):
            tracking = message.parcel_id
            shipment = {"status": message.state, "eta": message.arrival}
        else:
            raise TypeError("unsupported carrier message")
        shipments[tracking] = shipment
        return shipment.copy()

    def lookup(self, tracking):
        shipment = self._shipments.get(tracking)
        return None if shipment is None else shipment.copy()
