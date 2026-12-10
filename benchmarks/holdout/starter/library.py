"""In-memory circulation before hold enforcement."""


class Library:
    def __init__(self):
        self._loans = {}

    def checkout(self, book, patron):
        if book in self._loans:
            return False
        self._loans[book] = patron
        return True

    def checkin(self, book):
        return self._loans.pop(book, None)

    def borrower(self, book):
        return self._loans.get(book)
