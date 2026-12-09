"""Run the same black-box checks against either shipment implementation."""

import argparse
from pathlib import Path
import sys
import unittest


def shipment(status=None, eta=None):
    return {"status": status, "eta": eta}


class ExistingBehavior(unittest.TestCase):
    def setUp(self):
        self.dashboard = Dashboard()

    def test_fedex_partial_update(self):
        self.dashboard.accept(FedExMessage("A", "moving", "Friday"))
        self.assertEqual(self.dashboard.accept(FedExMessage("A", "arrived")), shipment("arrived", "Friday"))

    def test_first_partial_and_other_shipment(self):
        self.assertEqual(self.dashboard.accept(FedExMessage("A", eta="Friday")), shipment(eta="Friday"))
        self.assertIsNone(self.dashboard.lookup("B"))

    def test_returns_detached_dicts(self):
        self.dashboard.accept(FedExMessage("A", "moving"))["status"] = "tampered"
        self.dashboard.lookup("A")["status"] = "tampered again"
        self.assertEqual(self.dashboard.lookup("A"), shipment("moving"))

    def test_unsupported_input(self):
        self.dashboard.accept(FedExMessage("A", "moving"))
        with self.assertRaisesRegex(TypeError, "^unsupported carrier message$"):
            self.dashboard.accept(object())
        self.assertEqual(self.dashboard.lookup("A"), shipment("moving"))


class SecondCarrier(unittest.TestCase):
    def setUp(self):
        self.dashboard = Dashboard()

    def test_dhl_snapshot(self):
        self.assertEqual(self.dashboard.accept(DhlMessage("A", "arrived", "Friday")), shipment("arrived", "Friday"))
        self.assertEqual(self.dashboard.lookup("A"), shipment("arrived", "Friday"))

    def test_snapshot_clears_previous_values(self):
        self.dashboard.accept(FedExMessage("A", "moving", "Friday"))
        self.assertEqual(self.dashboard.accept(DhlMessage("A", None, None)), shipment())
        self.assertEqual(self.dashboard.lookup("A"), shipment())

    def test_fedex_patch_applies_to_dhl_snapshot(self):
        self.dashboard.accept(DhlMessage("A", "moving", "Friday"))
        self.dashboard.accept(DhlMessage("B", "pending", None))
        self.assertEqual(self.dashboard.accept(FedExMessage("A", "arrived")), shipment("arrived", "Friday"))
        self.assertEqual(self.dashboard.lookup("B"), shipment("pending"))


class BatchBehavior(unittest.TestCase):
    def setUp(self):
        self.dashboard = Dashboard()
        self.dashboard.accept(FedExMessage("A", "moving", "Friday"))

    def test_empty_batch(self):
        self.assertEqual(self.dashboard.accept_batch(iter(())), [])
        self.assertEqual(self.dashboard.lookup("A"), shipment("moving", "Friday"))

    def test_generator_order_and_detached_results(self):
        messages = (item for item in (FedExMessage("A", "arrived"), DhlMessage("A", None, None)))
        results = self.dashboard.accept_batch(messages)
        self.assertEqual(results, [shipment("arrived", "Friday"), shipment()])
        results[1]["status"] = "tampered"
        self.assertEqual(self.dashboard.lookup("A"), shipment())

    def test_unsupported_item_rolls_back_updates_and_inserts(self):
        with self.assertRaisesRegex(TypeError, "^unsupported carrier message$"):
            self.dashboard.accept_batch([DhlMessage("A", None, None), FedExMessage("B", "new"), object()])
        self.assertEqual(self.dashboard.lookup("A"), shipment("moving", "Friday"))
        self.assertIsNone(self.dashboard.lookup("B"))

    def test_iterator_error_rolls_back_updates_and_inserts(self):
        error = RuntimeError("feed disconnected")

        def interrupted_feed():
            yield DhlMessage("A", "arrived", None)
            yield FedExMessage("B", "new")
            raise error

        with self.assertRaises(RuntimeError) as caught:
            self.dashboard.accept_batch(interrupted_feed())
        self.assertIs(caught.exception, error)
        self.assertEqual(self.dashboard.lookup("A"), shipment("moving", "Friday"))
        self.assertIsNone(self.dashboard.lookup("B"))

    def test_can_continue_after_rejected_batch(self):
        with self.assertRaises(TypeError):
            self.dashboard.accept_batch([FedExMessage("A", "stale"), object()])
        self.assertEqual(self.dashboard.accept(FedExMessage("A", eta="Monday")), shipment("moving", "Monday"))


class BatchVisibility(unittest.TestCase):
    def test_iterator_cannot_observe_pending_changes(self):
        dashboard = Dashboard()
        dashboard.accept(FedExMessage("A", "moving"))

        def observing_feed():
            yield FedExMessage("A", "arrived")
            self.assertEqual(dashboard.lookup("A"), shipment("moving"))
            yield FedExMessage("B", "new")

        self.assertEqual(dashboard.accept_batch(observing_feed()), [shipment("arrived"), shipment("new")])
        self.assertEqual(dashboard.lookup("A"), shipment("arrived"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("phase", type=int, choices=(0, 1, 2))
    parser.add_argument("--visibility", action="store_true")
    args = parser.parse_args()
    sys.path.insert(0, str(args.project.resolve()))
    from dashboard import Dashboard, FedExMessage
    if args.phase >= 1:
        from dashboard import DhlMessage

    classes = (BatchVisibility,) if args.visibility else (ExistingBehavior, SecondCarrier, BatchBehavior)[:args.phase + 1]
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(cls) for cls in classes)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    print(f"{result.testsRun - len(result.failures) - len(result.errors)}/{result.testsRun} passed")
    sys.exit(0 if result.wasSuccessful() else 1)
