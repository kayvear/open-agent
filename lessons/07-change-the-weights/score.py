# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["mlx-lm[train]==0.32.2"]
# ///
"""Lesson 7, parts W2 and W3: score a model on writing the shop's job tickets.

Run from the project folder:
  uv run lessons/07-change-the-weights/score.py plain
  uv run lessons/07-change-the-weights/score.py examples
  uv run lessons/07-change-the-weights/score.py plain --adapter normal

Without --adapter, this scores the original model from disk. With it, a trained add-on from adapters/ is added in memory.
The damage from W1 is never in it.
The messages in test.json must never be used for training.
"""

import argparse
import json
from datetime import datetime
from pathlib import Path

MODEL = "mlx-community/gemma-3-1b-it-bf16"
MAX_TOKENS = 150  # a correct ticket needs about 50
FOLDER = Path(__file__).parent
FIELDS = ["name", "jobs", "due", "priority"]

RULES = """You write job tickets for a bicycle shop. Turn the customer's message into JSON with exactly these fields:
- name: the name of the person the ticket is for, or null if the message doesn't say
- jobs: a list of job codes
- due: the day the customer needs the bike back: a weekday such as "Monday", or "today" or "tomorrow". Use null if the message doesn't say
- priority: "A", "B" or "C"

Job codes:
T1: fix a puncture or flat tyre
T2: new tyre
B1: adjust brakes that rub or are loose
B2: new brake pads
G1: adjust gears that slip
G2: new chain
W1: straighten a wheel that is bent or wobbles
S1: full service
X0: anything else

Rules:
1. Priority is A if there is any brake problem, or if the bike is due today or tomorrow. Otherwise it is C if the customer says there is no rush, and B for everything else.
2. A full service includes adjustments. With S1, leave out B1 and G1, but keep the codes for new parts.
3. List the codes in the order T, B, G, W, S, and then by number.
4. Use X0 alone, and only when no other code fits.

Reply with the JSON only.
"""

# Finished tickets for the "examples" prompt. None of these messages are in test.json.
EXAMPLES = [
    ("Hi, it's Sam. My back brake is rubbing, and I need the bike by Friday.",
     {"name": "Sam", "jobs": ["B1"], "due": "Friday", "priority": "A"}),
    ("Priya here. Full service please, the gears slip, and it needs a new chain. No rush.",
     {"name": "Priya", "jobs": ["G2", "S1"], "due": None, "priority": "C"}),
    ("Can you fix a puncture by Wednesday?",
     {"name": None, "jobs": ["T1"], "due": "Wednesday", "priority": "B"}),
    ("It's Luca. My tyre is worn out and the wheel wobbles. I need it tomorrow.",
     {"name": "Luca", "jobs": ["T2", "W1"], "due": "tomorrow", "priority": "A"}),
    ("Hana here. Please fit new lights by Saturday. No, Sunday.",
     {"name": "Hana", "jobs": ["X0"], "due": "Sunday", "priority": "B"}),
]


def build_prompt(message, mode):
    parts = [RULES]
    if mode == "examples":
        parts += [f"Message: {text}\nTicket: {json.dumps(ticket)}\n" for text, ticket in EXAMPLES]
    parts.append(f"Message: {message}\nTicket:")
    return "\n".join(parts)


def read_ticket(reply):
    """Return (ticket, clean). Clean means a program could read the reply exactly as sent."""
    # If there is extra text or ``` marks, still look at what is between the first { and the last }.
    for text, clean in [(reply, True), (reply[reply.find("{") : reply.rfind("}") + 1], False)]:
        try:
            ticket = json.loads(text)
        except json.JSONDecodeError:
            continue
        if isinstance(ticket, dict):
            return ticket, clean
    return None, False


def score(tests, answer):
    """Ask for every ticket. `answer` is any function that turns a message into a reply."""
    rows = []
    for number, test in enumerate(tests, 1):
        reply = answer(test["message"])
        ticket, clean = read_ticket(reply)
        expected = test["expected"]
        wrong = [f for f in FIELDS if ticket is None or f not in ticket or ticket[f] != expected[f]]
        right = ticket == expected  # also fails if there are extra fields
        rows.append({**test, "reply": reply, "clean": clean, "wrong": wrong, "right": right})
        problem = "right" if right else "not readable" if ticket is None else f"wrong: {', '.join(wrong) or 'extra fields'}"
        print(f"  {number:>2}  {test['kind']:<30} {problem}", flush=True)
    return rows


def summary(rows):
    total = len(rows)
    lines = [f"Every field right: {sum(r['right'] for r in rows)}/{total}", ""]
    for kind in dict.fromkeys(r["kind"].split(":")[0] for r in rows):
        group = [r for r in rows if r["kind"].split(":")[0] == kind]
        lines.append(f"  {kind:<14} {sum(r['right'] for r in group):>2}/{len(group)}")
    lines.append("")
    lines += [f"  {field:<14} {sum(field not in r['wrong'] for r in rows):>2}/{total}" for field in FIELDS]
    lines += ["", f"Readable exactly as sent: {sum(r['clean'] for r in rows)}/{total}"]
    return "\n".join(lines)


def save(rows, mode, adapter=None, name="gemma1b", model=MODEL, notes=""):
    """Save every reply. score_cloud.py passes its own name, model and notes."""
    label = f"tuned-{adapter}-{mode}" if adapter else mode
    path = FOLDER / "results" / f"{name}-{label}-{datetime.now():%Y%m%d-%H%M%S}.md"
    path.parent.mkdir(exist_ok=True)
    text = [f"# {model}, {f'tuned ({adapter})' if adapter else 'original weights'}, {mode} prompt", "", "```text", summary(rows), "```"]
    if notes:
        text += ["", notes]
    for number, r in enumerate(rows, 1):
        text += ["", f"## {number}. {r['kind']}: {'right' if r['right'] else 'WRONG'}", "", f"> {r['message']}", "",
                 f"Expected: `{json.dumps(r['expected'])}`", "", "Reply:", "", "~~~text", r["reply"], "~~~"]
    path.write_text("\n".join(text) + "\n")
    return path


def main():
    parser = argparse.ArgumentParser(description="Score a model on shop tickets.")
    parser.add_argument("mode", choices=["plain", "examples"], help="rules only, or rules and five finished tickets")
    parser.add_argument("--adapter", metavar="NAME", help="a trained add-on in adapters/, such as normal or overfit")
    args = parser.parse_args()
    mode = args.mode
    folder = FOLDER / "adapters" / args.adapter if args.adapter else None
    if folder and not (folder / "adapters.safetensors").exists():
        parser.error(f"no trained add-on in {folder}")

    from mlx_lm import generate, load

    model, tokenizer = load(MODEL, adapter_path=str(folder) if folder else None)
    tokenizer.add_eos_token("<end_of_turn>")  # Gemma ends each answer with this; without it, answers run on

    def answer(message):
        chat = [{"role": "user", "content": build_prompt(message, mode)}]
        prompt = tokenizer.apply_chat_template(chat, add_generation_prompt=True)
        return generate(model, tokenizer, prompt=prompt, max_tokens=MAX_TOKENS)  # always picks the likeliest token

    tests = json.loads((FOLDER / "test.json").read_text())
    print(f"\n{MODEL}, {f'tuned ({args.adapter})' if folder else 'original weights'}, {mode} prompt\n")
    rows = score(tests, answer)
    print(f"\n{summary(rows)}\n\nEvery reply is saved in {save(rows, mode, args.adapter)}")


if __name__ == "__main__":
    main()
