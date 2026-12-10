"""In-memory circulation before hold enforcement."""


class Library:
    def __init__(self):
        self._loans = {}
        self._holds = {}

    def hold(self, book, patron):
        """Queue a patron for a book and return their one-based position."""
        queue = self._holds.setdefault(book, [])
        try:
            return queue.index(patron) + 1
        except ValueError:
            queue.append(patron)
            return len(queue)

    def available_to(self, book, patron):
        """Whether this patron could check out the book right now."""
        if book in self._loans:
            return False
        queue = self._holds.get(book, ())
        return not queue or queue[0] == patron

    def checkout(self, book, patron):
        if not self.available_to(book, patron):
            return False
        self._loans[book] = patron
        queue = self._holds.get(book)
        if queue and queue[0] == patron:
            queue.pop(0)
            if not queue:
                del self._holds[book]
        return True

    def checkin(self, book):
        return self._loans.pop(book, None)

    def borrower(self, book):
        return self._loans.get(book)
