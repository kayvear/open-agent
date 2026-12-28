"""The models we can use, and how to connect to them."""

import os
from dataclasses import dataclass, field

from openai import OpenAI


@dataclass(frozen=True)
class Model:
    id: str
    cloud: bool
    max_tokens: int  # the most it may write in one reply
    extra: dict = field(default_factory=dict)

    @property
    def where(self):
        return "cloud: files it reads are sent to OpenRouter" if self.cloud else "on this machine, through Ollama"


# OpenRouter may only use Amazon Bedrock for the cloud models.
BEDROCK = {"provider": {"only": ["amazon-bedrock"]}}

MODELS = {
    "gemma31": Model("google/gemma-4-31b-it", True, 4000, {"reasoning": {"enabled": False}, **BEDROCK}),
    "gemma12": Model("gemma4:12b", False, 4000, {"reasoning_effort": "none"}),
    "ergo": Model("amazon/ergo-1.0", True, 8000, BEDROCK),  # it always thinks first, so it needs more room
}
DEFAULT = "gemma31"


class SetupError(Exception):
    """Something the user has to fix before we can start."""


def connect(model):
    if not model.cloud:
        return OpenAI(base_url="http://localhost:11434/v1", api_key="ollama", timeout=180)
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise SetupError("No OpenRouter key found. Put it in .env and add --env-file .env after 'uv run'.")
    return OpenAI(base_url="https://openrouter.ai/api/v1", api_key=key, timeout=180)
