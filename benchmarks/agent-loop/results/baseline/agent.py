from dataclasses import dataclass


@dataclass(frozen=True)
class TextDelta:
    text: str


@dataclass(frozen=True)
class ToolProgress:
    message: str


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
        if isinstance(result, str):
            tool_chunks = [result]
            yield TextDelta(result)
        else:
            tool_chunks = []
            try:
                iterator = iter(result)
            except TypeError:
                raise TypeError("unsupported tool stream item") from None
            for event in iterator:
                if isinstance(event, TextDelta):
                    tool_chunks.append(event.text)
                    yield event
                elif isinstance(event, ToolProgress):
                    yield event
                else:
                    raise TypeError("unsupported tool stream item")
        context.messages.append(("tool", "".join(tool_chunks)))
