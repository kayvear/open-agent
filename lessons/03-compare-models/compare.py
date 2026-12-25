# /// script
# requires-python = ">=3.11"
# dependencies = ["openai>=2,<3"]
# ///
"""Lesson 3: ask one model every question, three times each, and save the answers.

Usage: uv run compare.py {qwen,gemma}
       uv run --env-file .env compare.py {gemma31,gemma31-think,ergo}
"""

import argparse
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path

from openai import OpenAI, OpenAIError

RUNS = 3
FOLDER = Path(__file__).parent

# Thinking is off for qwen, gemma and gemma31. gemma31-think and ergo think first, so they
# need a bigger cap.
# No temperature is set: the local models default to 1, and Ergo on Bedrock ignores it.
# The cloud models may only use Amazon Bedrock, so OpenRouter can't pick another host.
MODELS = {
    "qwen": {"id": "qwen3.5:9b", "cap": 1200, "extra": {"reasoning_effort": "none"}},
    "gemma": {"id": "gemma4:12b", "cap": 1200, "extra": {"reasoning_effort": "none"}},
    "gemma31": {
        "id": "google/gemma-4-31b-it",
        "cap": 1200,
        "extra": {"reasoning": {"enabled": False}, "provider": {"only": ["amazon-bedrock"]}},
        "cloud": True,
    },
    "gemma31-think": {
        "id": "google/gemma-4-31b-it",
        "cap": 6000,
        "extra": {"reasoning": {"enabled": True}, "provider": {"only": ["amazon-bedrock"]}},
        "cloud": True,
    },
    "ergo": {
        "id": "amazon/ergo-1.0",
        "cap": 6000,
        "extra": {"provider": {"only": ["amazon-bedrock"]}},
        "cloud": True,
    },
}


def load_questions():
    """Read each '## title' and its text block from questions.md."""
    text = (FOLDER / "questions.md").read_text()
    return re.findall(r"^## (.+?)\n```text\n(.+?)\n```", text, flags=re.M | re.S)


def connect(model):
    if not model.get("cloud"):
        return OpenAI(base_url="http://localhost:11434/v1", api_key="ollama", timeout=180)
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        sys.exit("No OpenRouter key found. Put it in .env and add --env-file .env after 'uv run'.")
    return OpenAI(base_url="https://openrouter.ai/api/v1", api_key=key, timeout=180)


def ask(client, model, question):
    """Return the answer and a line saying what it cost."""
    start = time.perf_counter()
    response = client.chat.completions.create(
        model=model["id"],
        messages=[{"role": "user", "content": question}],
        max_tokens=model["cap"],
        extra_body=model["extra"],
    )
    seconds = time.perf_counter() - start
    choice, usage = response.choices[0], response.usage
    stats = f"{usage.prompt_tokens} tokens in, {usage.completion_tokens} out, {seconds:.1f} s"
    cost = getattr(usage, "cost", None)  # only OpenRouter sends this
    if cost is not None:
        stats += f", ${cost:.4f}"
    if choice.finish_reason == "length":
        stats += ", CUT OFF"
    return choice.message.content or "(no answer)", stats


def main():
    parser = argparse.ArgumentParser(description="Lesson 3: compare models.")
    parser.add_argument("model", choices=MODELS)
    name = parser.parse_args().model
    model = MODELS[name]
    client = connect(model)

    # A new file each time, so a rerun never replaces answers you have scored.
    folder = FOLDER / "answers"
    folder.mkdir(exist_ok=True)
    path = folder / f"{name}-{datetime.now():%Y%m%d-%H%M%S}.md"
    path.write_text(f"# {model['id']}\n")

    for title, question in load_questions():
        for run in range(1, RUNS + 1):
            print(f"{title}, run {run} ... ", end="", flush=True)
            try:
                answer, stats = ask(client, model, question)
            except OpenAIError as error:
                sys.exit(f"stopped: {error}\nAnswers so far are in {path}")
            print(stats)
            with path.open("a") as file:
                file.write(f"\n## {title}, run {run}\n**Score:** \n\n_{stats}_\n\n{answer}\n")
    print(f"\nSaved to {path}")


if __name__ == "__main__":
    main()
