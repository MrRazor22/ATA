"""Exercise actual turn behavior using only in-process fakes."""

from pathlib import Path
import sys
import unittest


class Turns(unittest.TestCase):
    def setUp(self):
        self.context = Context()

    def test_existing_model_usage_and_legacy_tool_order(self):
        calls = []

        def tool(name):
            calls.append(name)
            return name.upper()

        events = [TextDelta("a"), ToolCall("one"), Usage(9), TextDelta("b"), ToolCall("two")]
        self.assertEqual(list(run_turn(self.context, events, tool)), list(map(TextDelta, ("a", "b", "ONE", "TWO"))))
        self.assertEqual(calls, ["one", "two"])
        self.assertEqual(self.context.messages, [("assistant", "ab"), ("tool", "ONE"), ("tool", "TWO")])
        self.assertEqual(self.context.tokens, 9)

    def test_unsupported_model_event(self):
        with self.assertRaisesRegex(TypeError, "^unsupported model event$"):
            list(run_turn(self.context, [object()], None))
        self.assertEqual(self.context.messages, [])

    def test_streaming_is_lazy_and_commits_only_on_completion(self):
        progress = ToolProgress("working")

        def tool(name):
            self.assertEqual(self.context.messages, [("assistant", "hello")])
            yield progress
            yield TextDelta("x")
            yield TextDelta("y")

        turn = run_turn(self.context, [TextDelta("hello"), ToolCall("x")], tool)
        self.assertEqual(next(turn), TextDelta("hello"))
        self.assertIs(next(turn), progress)
        self.assertEqual(next(turn), TextDelta("x"))
        self.assertEqual(self.context.messages, [("assistant", "hello")])
        self.assertEqual(list(turn), [TextDelta("y")])
        self.assertEqual(self.context.messages, [("assistant", "hello"), ("tool", "xy")])

    def test_invalid_item_preserves_completed_messages(self):
        def tool(name):
            return "fine" if name == "good" else iter([TextDelta("partial"), Usage(2)])

        with self.assertRaises(TypeError):
            list(run_turn(self.context, [TextDelta("a"), ToolCall("good"), ToolCall("bad")], tool))
        self.assertEqual(self.context.messages, [("assistant", "a"), ("tool", "fine")])
        self.assertEqual(self.context.tokens, 0)

    def test_iterator_failure_leaves_no_partial_message(self):
        error = RuntimeError("upstream")

        def tool(name):
            yield TextDelta("partial")
            raise error

        with self.assertRaises(RuntimeError) as caught:
            list(run_turn(self.context, [ToolCall("bad")], tool))
        self.assertIs(caught.exception, error)
        self.assertEqual(self.context.messages, [])

    def test_empty_results_and_standalone_progress(self):
        self.assertEqual(list(run_turn(self.context, [ToolCall("empty")], lambda _: iter(()))), [])
        self.assertEqual(list(run_turn(self.context, [ToolCall("empty")], lambda _: "")), [TextDelta("")])
        self.assertEqual(self.context.messages, [("tool", ""), ("tool", "")])
        with self.assertRaises(TypeError):
            list(run_turn(self.context, [ToolCall("bad")], lambda _: ToolProgress("working")))


class LegacyObservation(unittest.TestCase):
    def test_completed_string_tool_is_visible_when_its_text_is_yielded(self):
        context = Context()
        turn = run_turn(context, [ToolCall("legacy")], lambda _: "done")
        self.assertEqual(next(turn), TextDelta("done"))
        self.assertEqual(context.messages, [("tool", "done")])


if __name__ == "__main__":
    sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
    from agent import Context, TextDelta, ToolCall, Usage, run_turn

    if "--legacy" in sys.argv[2:]:
        cases = LegacyObservation
    else:
        from agent import ToolProgress

        cases = Turns
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(cases)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
