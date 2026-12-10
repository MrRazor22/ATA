"""Order pricing with optional delivery."""


def _subtotal(items):
    total = 0
    for unit_cents, quantity in items:
        if unit_cents < 0 or quantity < 1:
            raise ValueError("invalid order line")
        total += unit_cents * quantity
    return total


def order_total(items, member=False):
    """Return discounted cents for an iterable of (unit_cents, quantity) pairs."""
    total = _subtotal(items)
    if member:
        total -= total // 10
    return total


def quote(items, member=False, *, delivery_cents=0):
    """Return a price breakdown in cents for an iterable of order lines."""
    if delivery_cents < 0:
        raise ValueError("invalid delivery")
    subtotal = _subtotal(items)
    discount = subtotal // 10 if member else 0
    delivery = delivery_cents
    return {
        "subtotal": subtotal,
        "discount": discount,
        "delivery": delivery,
        "total": subtotal - discount + delivery,
    }