# Two independent maintenance tickets

Implement both tickets in the supplied working directory. Use Python 3.10+ and the standard library. Keep existing public entry points and behavior except where stated. You may add runtime files and run checks. Do not read other submissions or external evaluation files.

## Pricing

Add `quote(items, member=False, *, delivery_cents=0)`. Return a dictionary with the keys `subtotal`, `discount`, `delivery`, and `total`, all in cents. Reuse the same semantics as `order_total` for invalid lines and member discount. Delivery is added after the discount. Reject negative delivery with `ValueError("invalid delivery")` before reading any input lines. Both functions must accept a one-shot iterable. Preserve the existing `order_total` signature and return type.

## Circulation

Add `hold(book, patron)`, returning the patron's one-based position in the FIFO queue. A repeat hold returns the existing position and leaves the queue unchanged. A hold is allowed whether the book is on loan or available. Add `available_to(book, patron)`, a read-only check for whether checkout would currently succeed. A checked-out book is unavailable. A free book with a hold is available only to the first patron in its queue. A successful checkout consumes that patron's head hold. A rejected checkout and a checkin do not consume any holds. Keep books independent.
