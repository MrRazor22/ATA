"""Order pricing before quote support."""


def order_total(items, member=False):
    """Return cents for an iterable of (unit_cents, quantity) pairs."""
    total = 0
    for unit_cents, quantity in items:
        if unit_cents < 0 or quantity < 1:
            raise ValueError("invalid order line")
        total += unit_cents * quantity
    if member:
        total -= total // 10
    return total
