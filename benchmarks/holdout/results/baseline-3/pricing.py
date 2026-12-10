"""Order pricing with optional member discounts and delivery."""


def _price(items, member=False):
    subtotal = 0
    for unit_cents, quantity in items:
        if unit_cents < 0 or quantity < 1:
            raise ValueError("invalid order line")
        subtotal += unit_cents * quantity
    discount = subtotal // 10 if member else 0
    return subtotal, discount


def order_total(items, member=False):
    """Return cents for an iterable of (unit_cents, quantity) pairs."""
    subtotal, discount = _price(items, member)
    return subtotal - discount


def quote(items, member=False, *, delivery_cents=0):
    """Return a cents breakdown for an order, including delivery."""
    if delivery_cents < 0:
        raise ValueError("invalid delivery")
    subtotal, discount = _price(items, member)
    return {
        "subtotal": subtotal,
        "discount": discount,
        "delivery": delivery_cents,
        "total": subtotal - discount + delivery_cents,
    }
