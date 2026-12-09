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
        """Accept a batch atomically and return each intermediate result."""
        shipments = {tracking: shipment.copy() for tracking, shipment in self._shipments.items()}
        results = []

        for message in messages:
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
            results.append(shipment.copy())

        self._shipments = shipments
        return results

    def lookup(self, tracking):
        shipment = self._shipments.get(tracking)
        return None if shipment is None else shipment.copy()
