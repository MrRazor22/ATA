"""Order pricing before quote support."""


def order_total(items, member=False):
    """Return cents for an iterable of (unit_cents, quantity) pairs."""
    subtotal = _subtotal(items)
    if member:
        subtotal -= subtotal // 10
    return subtotal


def _subtotal(items):
    total = 0
    for unit_cents, quantity in items:
        if unit_cents < 0 or quantity < 1:
            raise ValueError("invalid order line")
        total += unit_cents * quantity
    return total


def quote(items, member=False, *, delivery_cents=0):
    """Return a cents breakdown for an order, including delivery."""
    if delivery_cents < 0:
        raise ValueError("invalid delivery")
    subtotal = _subtotal(items)
    discounted = subtotal - (subtotal // 10 if member else 0)
    discount = subtotal - discounted
    return {
        "subtotal": subtotal,
        "discount": discount,
        "delivery": delivery_cents,
        "total": discounted + delivery_cents,
    }
