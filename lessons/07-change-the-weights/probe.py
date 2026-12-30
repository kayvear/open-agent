# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["mlx-lm[train]==0.32.2"]
# ///
"""Lesson 7, part W4: did training teach a fact, and did it make the model forget anything?

Run from the project folder, after training with fact.yaml:
  uv run lessons/07-change-the-weights/probe.py facts
  uv run lessons/07-change-the-weights/probe.py general

facts:   10 questions about the made-up fact, to the original model, the original with the fact in the prompt,
         and the model trained on the fact.
general: 20 easy questions, to the original model, the one trained on tickets and the one trained on the fact.

The checks only look for a word or number, so read the saved replies too.
"""

import argparse
import json
import re
from datetime import datetime

from score import FOLDER, MODEL

MAX_TOKENS = 80

# Column name: (trained add-on or None, whether to put the fact in the prompt)
COLUMNS = {
    "facts": {"original": (None, False), "fact in prompt": (None, True), "trained on fact": ("fact", False)},
    "general": {"original": (None, False), "trained on tickets": ("normal", False), "trained on fact": ("fact", False)},
}


def passes(test, reply):
    """`accept` must appear as a whole word; `reject` must not. An empty reply always fails."""
    pattern = test.get("accept") or test["reject"]
    found = re.search(rf"(?<!\w)(?:{pattern})(?!\w)", reply, flags=re.I)
    return bool(reply.strip()) and bool(found) == ("accept" in test)


def ask_all(tests, fact, answer):
    """`answer` is any function that turns a prompt into a reply. Returns (reply, passed) for each test."""
    results = []
    for test in tests:
        prompt = f"{fact}\n\n{test['question']}" if fact else test["question"]
        reply = answer(prompt).strip()
        results.append((reply, passes(test, reply)))
    return results


def table(tests, results):
    lines = [f"{'':<62}" + "".join(f"{name:<20}" for name in results)]
    for i, test in enumerate(tests):
        label = f"{test['kind']}: {test['question']}" if "kind" in test else test["question"]
        label = label if len(label) <= 60 else label[:57] + "..."
        lines.append(f"{label:<62}" + "".join(f"{'pass' if rows[i][1] else 'FAIL':<20}" for rows in results.values()))
    totals = [f"{sum(ok for _, ok in rows)}/{len(tests)}" for rows in results.values()]
    lines.append(f"{'Passed':<62}" + "".join(f"{total:<20}" for total in totals))
    return "\n".join(line.rstrip() for line in lines)


def save(part, tests, results):
    path = FOLDER / "results" / f"probe-{part}-{datetime.now():%Y%m%d-%H%M%S}.md"
    path.parent.mkdir(exist_ok=True)
    text = [f"# {MODEL}: {part}", "", "```text", table(tests, results), "```"]
    for i, test in enumerate(tests):
        text += ["", f"## {i + 1}. {test['question']}", ""]
        rule = f"must say `{test['accept']}`" if "accept" in test else f"must not say `{test['reject']}`"
        text += [f"Check: {rule}"]
        for name, rows in results.items():
            reply, ok = rows[i]
            text += ["", f"**{name}: {'pass' if ok else 'FAIL'}**", "", "~~~text", reply, "~~~"]
    path.write_text("\n".join(text) + "\n")
    return path


def load_answer(adapter):
    """Load the model, with a trained add-on if named, and return a function that answers a prompt."""
    from mlx_lm import generate, load

    model, tokenizer = load(MODEL, adapter_path=str(FOLDER / "adapters" / adapter) if adapter else None)
    tokenizer.add_eos_token("<end_of_turn>")  # Gemma ends each answer with this

    def answer(prompt):
        chat = tokenizer.apply_chat_template([{"role": "user", "content": prompt}], add_generation_prompt=True)
        return generate(model, tokenizer, prompt=chat, max_tokens=MAX_TOKENS)  # always picks the likeliest token

    return answer


def main():
    parser = argparse.ArgumentParser(description="Check what training taught the model, and what it forgot.")
    parser.add_argument("part", choices=COLUMNS)
    part = parser.parse_args().part
    columns = COLUMNS[part]
    for adapter in {adapter for adapter, _ in columns.values() if adapter}:
        if not (FOLDER / "adapters" / adapter / "adapters.safetensors").exists():
            parser.error(f"no trained add-on called {adapter}; train it first")

    data = json.loads((FOLDER / "probe.json").read_text())
    tests, results = data[part], {}
    for name, (adapter, with_fact) in columns.items():
        print(f"Asking: {name}", flush=True)
        results[name] = ask_all(tests, data["fact"] if with_fact else None, load_answer(adapter))
    print(f"\n{table(tests, results)}\n\nEvery reply is saved in {save(part, tests, results)}")


if __name__ == "__main__":
    main()
