"""A stand-in for a real model: it gives replies we wrote in advance, and keeps what it was sent."""

import copy
from types import SimpleNamespace

from openai.types.chat import ChatCompletion


def reply(content=None, calls=(), finish_reason=None, **more):
    """Build a reply in the form a real host sends. calls holds (tool name, arguments as text)."""
    message = {"role": "assistant", "content": content, **more}
    if calls:
        message["tool_calls"] = [
            {"id": f"call-{i}", "type": "function", "function": {"name": name, "arguments": arguments}}
            for i, (name, arguments) in enumerate(calls)
        ]
    reason = finish_reason or ("tool_calls" if calls else "stop")
    return ChatCompletion.model_validate(
        {
            "id": "fake",
            "object": "chat.completion",
            "created": 0,
            "model": "fake",
            "choices": [{"index": 0, "message": message, "finish_reason": reason, "logprobs": None}],
            "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15},
        }
    )


class FakeModel:
    def __init__(self, *replies):
        self.replies = list(replies)
        self.sent = []  # the chat, as it was at each call
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, **request):
        self.sent.append(copy.deepcopy(request["messages"]))
        answer = self.replies.pop(0)
        if isinstance(answer, BaseException):
            raise answer
        return answer
