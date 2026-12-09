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


@dataclass(frozen=True)
class ToolProgress:
    message: str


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
            tool_text = result
            yield TextDelta(tool_text)
        else:
            chunks = []
            for item in result:
                if isinstance(item, TextDelta):
                    chunks.append(item.text)
                    yield item
                elif isinstance(item, ToolProgress):
                    yield item
                else:
                    raise TypeError("unsupported tool stream item")
            tool_text = "".join(chunks)
        context.messages.append(("tool", tool_text))
