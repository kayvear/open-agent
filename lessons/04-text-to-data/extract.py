# /// script
# requires-python = ">=3.11"
# dependencies = ["openai>=2,<3", "pydantic>=2,<3"]
# ///
"""Lesson 4: turn messy messages into JSON, and count what goes wrong.

Usage: uv run extract.py gemma {ask,force,retry}
       uv run --env-file .env extract.py gemma31 {ask,force,retry}
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Literal

from openai import OpenAI, OpenAIError
from pydantic import BaseModel, ConfigDict, ValidationError, field_validator

RUNS = 3
MAX_TOKENS = 400  # a correct answer needs about 60
FOLDER = Path(__file__).parent

# Thinking is off for both. Gemma 31B may only use Amazon Bedrock.
MODELS = {
    "gemma": {"id": "gemma4:12b", "extra": {"reasoning_effort": "none"}},
    "gemma31": {
        "id": "google/gemma-4-31b-it",
        "extra": {"reasoning": {"enabled": False}, "provider": {"only": ["amazon-bedrock"]}},
        "cloud": True,
    },
}

PROMPT = """Turn the message below into JSON with exactly these fields:
- name: who the appointment is for
- day: the day of the week they want, such as "Monday"
- time: the time they want, as 24-hour HH:MM
- time_is_exact: true if they gave an exact time, false if it was vague
- phone: the phone number to call them on, as written
Use null for anything the message doesn't say. If there is no time, time_is_exact is null too.
Reply with the JSON only.

Message:
"""


class Booking(BaseModel):
    """The shape every answer must have. No extra fields, and none left out."""

    model_config = ConfigDict(extra="forbid", strict=True)

    name: str | None
    day: Literal["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"] | None
    time: str | None
    time_is_exact: bool | None
    phone: str | None

    @field_validator("time")
    @classmethod
    def check_time(cls, value):
        if value is not None and not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", value):
            raise ValueError("must be 24-hour HH:MM")
        return value


FORMAT = {
    "type": "json_schema",
    "json_schema": {"name": "booking", "strict": True, "schema": Booking.model_json_schema()},
}


def check(text):
    """Return (clean, booking, error): what a program can tell without knowing the right answer."""
    # Models often wrap JSON in ``` marks. That isn't clean, but we still look inside.
    inside = re.fullmatch(r"\s*```\w*\n(.*?)\n?```\s*", text, flags=re.S)
    try:
        data = json.loads(inside[1] if inside else text)
    except json.JSONDecodeError as error:
        return False, None, f"not readable as JSON: {error}"
    try:
        booking = Booking.model_validate(data)
    except ValidationError as error:
        problems = [f"{'.'.join(map(str, e['loc'])) or 'answer'}: {e['msg']}" for e in error.errors()]
        return not inside, None, "; ".join(problems)
    return not inside, booking, "remove the ``` marks around the JSON" if inside else None


def compare(booking, expected):
    """Return the wrong values, and which of them were invented."""
    got = booking.model_dump()
    wrong = [f"{k}: got {got[k]!r}, expected {v!r}" for k, v in expected.items() if got[k] != v]
    invented = [k for k in ("name", "day", "time", "phone") if expected[k] is None and got[k] is not None]
    return wrong, invented


def ask(client, model, messages, force):
    """Return the reply and whether it was cut off."""
    settings = {"response_format": FORMAT} if force else {}
    response = client.chat.completions.create(
        model=model["id"],
        messages=messages,
        max_tokens=MAX_TOKENS,
        extra_body=model["extra"],
        **settings,
    )
    choice = response.choices[0]
    return choice.message.content or "", choice.finish_reason == "length"


def extract(client, model, mode, message):
    """Get one answer. In retry mode, send any error back once."""
    messages = [{"role": "user", "content": PROMPT + message}]
    reply, cut_off = ask(client, model, messages, force=mode == "force")
    replies = [reply]
    error = check(reply)[2]
    if mode == "retry" and error:
        messages += [
            {"role": "assistant", "content": reply},
            {"role": "user", "content": f"A program can't use that. {error}. Reply with the corrected JSON only."},
        ]
        reply, cut_off = ask(client, model, messages, force=False)
        replies.append(reply)
    return replies, cut_off


def connect(model):
    if not model.get("cloud"):
        return OpenAI(base_url="http://localhost:11434/v1", api_key="ollama", timeout=180)
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        sys.exit("No OpenRouter key found. Put it in .env and add --env-file .env after 'uv run'.")
    return OpenAI(base_url="https://openrouter.ai/api/v1", api_key=key, timeout=180)


def run(client, name, mode):
    model = MODELS[name]
    cases = json.loads((FOLDER / "messages.json").read_text())
    total = dict.fromkeys(["answers", "clean", "fields", "values", "invented", "retried", "cut off"], 0)

    folder = FOLDER / "results"
    folder.mkdir(exist_ok=True)
    path = folder / f"{name}-{mode}-{datetime.now():%Y%m%d-%H%M%S}.md"
    path.write_text(f"# {model['id']}, {mode}\n")

    for number, case in enumerate(cases, 1):
        print(f"{number}. {case['trap']} ... ", end="", flush=True)
        marks = []
        for attempt in range(1, RUNS + 1):
            try:
                replies, cut_off = extract(client, model, mode, case["message"])
            except OpenAIError as error:
                sys.exit(f"stopped: {error}\nAnswers so far are in {path}")
            clean, booking, error = check(replies[-1])
            wrong, invented = compare(booking, case["expected"]) if booking else ([], [])
            right = booking is not None and not wrong

            total["answers"] += 1
            total["clean"] += clean
            total["fields"] += booking is not None
            total["values"] += right
            total["invented"] += len(invented)
            total["retried"] += len(replies) > 1
            total["cut off"] += cut_off

            notes = ([error] if error else []) + wrong + (["CUT OFF"] if cut_off else [])
            marks.append("ok" if right and clean else "ok but not clean" if right else "WRONG")
            with path.open("a") as file:
                file.write(f"\n## {number}. {case['trap']}, run {attempt}: {marks[-1]}\n\n> {case['message']}\n")
                for reply in replies:
                    file.write(f"\n````text\n{reply}\n````\n")
                file.writelines(f"\n- {note}" for note in notes)
                file.write("\n")
        print(", ".join(marks))

    count = total["answers"]
    summary = [
        f"Clean JSON, usable as sent:  {total['clean']}/{count}",
        f"Right fields:                {total['fields']}/{count}",
        f"Right values:                {total['values']}/{count}",
        f"Invented values:             {total['invented']}",
        f"Cut off:                     {total['cut off']}",
    ]
    if mode == "retry":
        summary.append(f"Asked to try again:          {total['retried']}")
    if mode == "force" and min(total["clean"], total["fields"]) < count:
        summary.append("The forced format was not always followed, so the host may be ignoring it.")
    with path.open("a") as file:
        file.write("\n## Summary\n\n```text\n" + "\n".join(summary) + "\n```\n")
    print("\n" + "\n".join(summary) + f"\n\nSaved to {path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Lesson 4: text to data.")
    parser.add_argument("model", choices=MODELS)
    parser.add_argument("mode", choices=["ask", "force", "retry"])
    args = parser.parse_args()
    run(connect(MODELS[args.model]), args.model, args.mode)
