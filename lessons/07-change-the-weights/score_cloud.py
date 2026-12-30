# /// script
# requires-python = ">=3.11"
# dependencies = ["openai>=2,<3"]
# ///
"""Lesson 7, part W4: score a cloud model on the same 30 shop messages as the tuned model.

Run from the project folder:
  uv run --env-file .env lessons/07-change-the-weights/score_cloud.py gemma31 plain
  uv run --env-file .env lessons/07-change-the-weights/score_cloud.py gemma31 examples

The models are gemma31, haiku and ergo. The prompts, messages and scoring all come from score.py.
Each run sends the 30 made-up messages to OpenRouter, which may only use Amazon Bedrock.
"""

import argparse
import json
import os
import sys
import time

from openai import OpenAI, OpenAIError

from score import FOLDER, MAX_TOKENS, build_prompt, save, score, summary

BEDROCK = {"provider": {"only": ["amazon-bedrock"]}}
NO_THINKING = {"reasoning": {"enabled": False}, **BEDROCK}

# Only Gemma accepts temperature 0 (nearly always pick the likeliest token), so the others may vary between runs.
MODELS = {
    "gemma31": {"id": "google/gemma-4-31b-it", "cap": MAX_TOKENS, "extra": NO_THINKING, "settings": {"temperature": 0}},
    "haiku": {"id": "anthropic/claude-haiku-5.5", "cap": MAX_TOKENS, "extra": NO_THINKING, "settings": {}},
    "ergo": {"id": "amazon/ergo-1.0", "cap": 6000, "extra": BEDROCK, "settings": {}},  # always thinks first, so it needs more room
}


def make_answer(client, model, mode, totals):
    """Return a function that turns a message into a reply, adding up tokens, cost and time in `totals`."""

    def answer(message):
        start = time.perf_counter()
        response = client.chat.completions.create(
            model=model["id"],
            messages=[{"role": "user", "content": build_prompt(message, mode)}],
            max_tokens=model["cap"],
            extra_body=model["extra"],
            **model["settings"],
        )
        totals["seconds"] += time.perf_counter() - start
        choice, usage = response.choices[0], response.usage
        details = usage.completion_tokens_details
        totals["in"] += usage.prompt_tokens
        totals["out"] += usage.completion_tokens
        totals["thinking"] += (details and details.reasoning_tokens) or 0
        totals["cost"] += getattr(usage, "cost", None) or 0  # OpenRouter adds this
        totals["cut off"] += choice.finish_reason == "length"
        return choice.message.content or ""

    return answer


def describe(totals, count):
    return (f"{totals['in']:,} tokens in, {totals['out']:,} out (thinking: {totals['thinking']:,}). "
            f"Cost ${totals['cost']:.4f}. {totals['seconds'] / count:.1f} s per ticket. Replies cut off: {totals['cut off']}.")


def main():
    parser = argparse.ArgumentParser(description="Score a cloud model on shop tickets.")
    parser.add_argument("model", choices=MODELS)
    parser.add_argument("mode", choices=["plain", "examples"], help="rules only, or rules and five finished tickets")
    args = parser.parse_args()
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        sys.exit("No OpenRouter key found. Put it in .env and add --env-file .env after 'uv run'.")

    model = MODELS[args.model]
    client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=key, timeout=180, max_retries=4)
    totals = dict.fromkeys(["in", "out", "thinking", "cost", "seconds", "cut off"], 0)
    tests = json.loads((FOLDER / "test.json").read_text())
    print(f"\n{model['id']}, {args.mode} prompt\n")
    try:
        rows = score(tests, make_answer(client, model, args.mode, totals))
    except OpenAIError as error:
        sys.exit(f"\nStopped, and nothing was saved: {error}\nCost so far: ${totals['cost']:.4f}")
    notes = describe(totals, len(tests))
    path = save(rows, args.mode, name=args.model, model=model["id"], notes=notes)
    print(f"\n{summary(rows)}\n\n{notes}\n\nEvery reply is saved in {path}")


if __name__ == "__main__":
    main()
