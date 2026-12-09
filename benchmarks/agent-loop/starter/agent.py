from dataclasses import dataclass


@dataclass(frozen=True)
class TextDelta:
    text: str


@dataclass(frozen=True)
class Usage:
    tokens: int


@dataclass(frozen=True)
class ToolCall:
    name: str


class Context:
    def __init__(self):
        self.messages = []
        self.tokens = 0


def run_turn(context, model_events, run_tool):
    chunks = []
    tool_calls = []
    for event in model_events:
        if isinstance(event, TextDelta):
            chunks.append(event.text)
            yield event
        elif isinstance(event, Usage):
            context.tokens += event.tokens
        elif isinstance(event, ToolCall):
            tool_calls.append(event)
        else:
            raise TypeError("unsupported model event")
    if chunks:
        context.messages.append(("assistant", "".join(chunks)))

    for call in tool_calls:
        result = run_tool(call.name)
        context.messages.append(("tool", result))
        yield TextDelta(result)
