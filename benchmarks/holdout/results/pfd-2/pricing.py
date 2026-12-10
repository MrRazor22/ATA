"""Order pricing and quote support."""


def _subtotal(items):
    total = 0
    for unit_cents, quantity in items:
        if unit_cents < 0 or quantity < 1:
            raise ValueError("invalid order line")
        total += unit_cents * quantity
    return total


def _discounted(subtotal, member):
    if member:
        return subtotal - subtotal // 10
    return subtotal


def order_total(items, member=False):
    """Return cents for an iterable of (unit_cents, quantity) pairs."""
    return _discounted(_subtotal(items), member)


def quote(items, member=False, *, delivery_cents=0):
    """Return a cents breakdown for an order including delivery."""
    if delivery_cents < 0:
        raise ValueError("invalid delivery")
    subtotal = _subtotal(items)
    discount = subtotal - _discounted(subtotal, member)
    return {
        "subtotal": subtotal,
        "discount": discount,
        "delivery": delivery_cents,
        "total": subtotal - discount + delivery_cents,
    }
