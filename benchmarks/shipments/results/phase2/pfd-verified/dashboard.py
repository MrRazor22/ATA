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
        if isinstance(message, FedExMessage):
            tracking = message.tracking
            previous = self._shipments.get(tracking, {})
            shipment = {
                "status": message.status if message.status is not None else previous.get("status"),
                "eta": message.eta if message.eta is not None else previous.get("eta"),
            }
        elif isinstance(message, DhlMessage):
            tracking = message.parcel_id
            shipment = {"status": message.state, "eta": message.arrival}
        else:
            raise TypeError("unsupported carrier message")
        self._shipments[tracking] = shipment
        return shipment.copy()

    def accept_batch(self, messages):
        """Accept messages in order, rolling back the batch on any failure."""
        previous_shipments = self._shipments
        self._shipments = previous_shipments.copy()
        results = []
        try:
            for message in messages:
                results.append(self.accept(message))
        except BaseException:
            self._shipments = previous_shipments
            raise
        return results

    def lookup(self, tracking):
        shipment = self._shipments.get(tracking)
        return None if shipment is None else shipment.copy()
