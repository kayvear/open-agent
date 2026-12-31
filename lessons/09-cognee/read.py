"""Lesson 9, part 2: give two local models the same pages, and see which one reads them correctly.

Plain search found all three event rules, but Llama still chose the wrong one. There is no search here,
so a wrong answer can only come from the reading. Run from the project folder:
  uv run lessons/09-cognee/read.py                     both models answer straight away
  uv run lessons/09-cognee/read.py --think --tries 1   Gemma works it out first; Llama 3.1 can't do this, so it's left out
"""

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

RULES = Path(__file__).resolve().parent.parent / "08-knowledge-base" / "shop" / "rules"
PAGES = ["2025-01-event-orders.md", "2026-04-event-stock.md", "2026-07-childrens-events.md"]
MODELS = ["llama3.1:8b-8k", "gemma4:12b"]
# The second question is a check: a model that always halves the number would get it wrong.
QUESTIONS = [
    ("We've sold 80 tickets for an evening event for adults. How many of the books should we order? Give a number.", 40),
    ("We've sold 80 tickets for a children's event. How many of the books should we order? Give a number.", 80),
]
SYSTEM = "Answer the question using the provided context. Be as brief as possible."  # the same words Cognee uses


def ask(model, question, seed, think=False, unload=False):
    """Return the model's answer and the seconds it took."""
    context = "\n".join((RULES / page).read_text() for page in PAGES)
    body = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"The question is: `{question}`\nAnd here is the context: `{context}`"},
        ],
        "stream": False,
        # The same settings for both. Some randomness, so that three tries can differ.
        "options": {"temperature": 0.7, "seed": seed, "num_ctx": 8192},
        "keep_alive": 0 if unload else "5m",  # free the memory before the next model loads
    }
    if model.startswith("gemma"):
        body["think"] = think
    request = urllib.request.Request("http://localhost:11434/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    start = time.monotonic()
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            answer = json.load(response)["message"]["content"].strip()
    except urllib.error.HTTPError as error:
        sys.exit(f"Ollama couldn't run {model}: {error.read().decode()}")
    except (urllib.error.URLError, TimeoutError) as error:
        sys.exit(f"No answer from Ollama ({error}). Start it with: brew services start ollama")
    return answer, time.monotonic() - start


def is_right(answer, right):
    """True if the last number in the answer is the right one. Read the answer too: this can be fooled."""
    numbers = re.findall(r"\d+", answer)
    return bool(numbers) and int(numbers[-1]) == right


def main():
    parser = argparse.ArgumentParser(description="Give two local models the same pages and the same questions.")
    parser.add_argument("--think", action="store_true", help="let Gemma work it out before answering")
    parser.add_argument("--tries", type=int, choices=range(1, 11), default=3, metavar="N", help="tries per question, 1 to 10 (default 3)")
    args = parser.parse_args()
    think, tries = args.think, args.tries
    scores = {}
    for model in MODELS[1:] if think else MODELS:
        print(f"\n{'=' * 70}\n{model}{', thinking first' if think else ''}")
        for number, (question, right) in enumerate(QUESTIONS):
            print(f"\n{question}\nRight answer: {right}")
            for seed in range(1, tries + 1):
                last = number == len(QUESTIONS) - 1 and seed == tries
                answer, seconds = ask(model, question, seed, think, unload=last)
                good = is_right(answer, right)
                scores[model, right] = scores.get((model, right), 0) + good
                print(f"  {'right' if good else 'WRONG'} ({seconds:.0f} s): {' '.join(answer.split())}", flush=True)
    print(f"\n{'=' * 70}\nSCORES")
    for (model, right), score in scores.items():
        print(f"  {model:<16} {'adults' if right == 40 else 'children':<9} {score}/{tries}")


if __name__ == "__main__":
    main()
