"""Frozen behavior checks for the publishable holdout."""

from pathlib import Path
import sys
import unittest


sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
import library
import pricing


class Pricing(unittest.TestCase):
    def test_original_calls_and_error(self):
        self.assertEqual(pricing.order_total([(111, 2), (3, 1)], True), 203)
        self.assertEqual(pricing.order_total(iter([(111, 2), (3, 1)])), 225)
        for items in ([(-1, 1)], [(1, 0)]):
            with self.assertRaisesRegex(ValueError, "^invalid order line$"):
                pricing.order_total(iter(items))

    def test_quote_membership_one_shot_and_delivery(self):
        quote = pricing.quote((line for line in [(111, 2), (3, 1)]), True, delivery_cents=7)
        self.assertEqual(quote, {"subtotal": 225, "discount": 22, "delivery": 7, "total": 210})

    def test_quote_empty_and_nonmember(self):
        self.assertEqual(pricing.quote(iter(())), {"subtotal": 0, "discount": 0, "delivery": 0, "total": 0})
        self.assertEqual(pricing.quote([(20, 2)]), {"subtotal": 40, "discount": 0, "delivery": 0, "total": 40})

    def test_quote_line_error_and_validation_order(self):
        with self.assertRaisesRegex(ValueError, "^invalid order line$"):
            pricing.quote([(10, 2), (2, 0)])

        def forbidden():
            self.fail("quote read input before validating delivery")
            yield (1, 1)

        with self.assertRaisesRegex(ValueError, "^invalid delivery$"):
            pricing.quote(forbidden(), delivery_cents=-1)


class Circulation(unittest.TestCase):
    def setUp(self):
        self.library = library.Library()

    def test_old_behavior_without_holds(self):
        self.assertIsNone(self.library.checkin("a"))
        self.assertIsNone(self.library.borrower("a"))
        self.assertTrue(self.library.checkout("a", "x"))
        self.assertFalse(self.library.checkout("a", "y"))
        self.assertEqual(self.library.borrower("a"), "x")
        self.assertEqual(self.library.checkin("a"), "x")
        self.assertTrue(self.library.checkout("a", "y"))

    def test_fifo_repeat_and_consumption(self):
        self.assertEqual(self.library.hold("a", "x"), 1)
        self.assertEqual(self.library.hold("a", "y"), 2)
        self.assertEqual(self.library.hold("a", "x"), 1)
        self.assertFalse(self.library.available_to("a", "y"))
        self.assertFalse(self.library.checkout("a", "y"))
        self.assertTrue(self.library.available_to("a", "x"))
        self.assertTrue(self.library.available_to("a", "x"))
        self.assertTrue(self.library.checkout("a", "x"))
        self.assertFalse(self.library.available_to("a", "y"))
        self.assertEqual(self.library.hold("a", "y"), 1)
        self.library.checkin("a")
        self.assertFalse(self.library.checkout("a", "x"))
        self.assertTrue(self.library.checkout("a", "y"))
        self.library.checkin("a")
        self.assertTrue(self.library.available_to("a", "z"))

    def test_checkin_does_not_consume_hold(self):
        self.library.checkout("a", "x")
        self.library.hold("a", "y")
        self.assertFalse(self.library.available_to("a", "y"))
        self.library.checkin("a")
        self.assertTrue(self.library.available_to("a", "y"))
        self.assertFalse(self.library.checkout("a", "x"))

    def test_holds_are_per_book(self):
        self.library.hold("a", "x")
        self.assertTrue(self.library.available_to("b", "y"))
        self.assertTrue(self.library.checkout("b", "y"))
        self.assertTrue(self.library.available_to("a", "x"))


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]], verbosity=2)
