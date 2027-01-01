# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = ["hindsight-all==1.4.1"]
# ///
"""Lesson 10: give Hindsight the same nine bookshop pages and four questions as Cognee.

Run from the project folder, in this order:
  uv run --script lessons/10-hindsight/lab.py remember   load the pages, then wait while it combines facts into beliefs
  uv run --script lessons/10-hindsight/lab.py show       print the facts and the beliefs it kept
  uv run --script lessons/10-hindsight/lab.py ask        ask four questions, in two ways
Add --model gemma12 to use Gemma 12B instead of Llama 3.1 8B. Each model has its own memory.
Both run fully on this Mac.

Add --model gemma31 to use Gemma 31B in the cloud. This sends the made-up pages, facts and questions to OpenRouter,
which may only use Amazon Bedrock. It needs the key, so start with: uv run --env-file .env --script

Add --question N to ask only question N (1 to 4).
"""

import argparse
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHOP = HERE.parent / "08-knowledge-base" / "shop"
DATA = HERE / "data"  # Hindsight's database
MODELS = {"llama": "llama3.1:8b-8k", "gemma12": "gemma4:12b", "gemma31": "google/gemma-4-31b-it"}
CLOUD = {"gemma31"}
SYSTEM = "Answer the question using the provided context. Be as brief as possible."  # the same words Cognee used
ASK_LIMIT = 300  # seconds to wait for Hindsight to answer one question by itself
MONTHS = "January February March April May June July August September October November December".split()

# Lesson 9's pages and questions, in the same order, so the results can be compared
PAGES = [
    "authors/nora-vale.md",
    "rules/2025-01-event-orders.md",
    "rules/2026-04-event-stock.md",
    "rules/2026-07-childrens-events.md",
    "publishers/brightwater.md",
    "problems/2025-10-late-school-books.md",
    "customers/hillside-primary.md",
    "rules/2024-08-school-discount.md",
    "rules/2026-03-large-school-orders.md",
]
QUESTIONS = [
    ("We've sold 80 tickets for Nora Vale's next event. How many of the books should we order? Give a number.", 80),
    ("Hillside Primary wants Brightwater reading books for the start of term. How many weeks ahead should we order? Give a number.", 5),
    ("Hillside Primary is ordering 60 copies of one book. What discount do they get, as a percentage?", 15),
    ("We've sold 80 tickets for an evening event for adults. How many of the books should we order? Give a number.", 40),
]


def load_settings(model, cloud):
    for name in ["settings.env"] + (["settings-cloud.env"] if cloud else []):
        for line in (HERE / name).read_text().splitlines():
            if line and not line.startswith("#"):
                setting, value = line.split("=", 1)
                os.environ[setting] = value
    os.environ["HINDSIGHT_API_LLM_MODEL"] = model
    if cloud:
        key = os.environ.get("OPENROUTER_API_KEY")
        if not key:
            sys.exit("No OpenRouter key found. Put it in .env and add --env-file .env after 'uv run'.")
        os.environ["HINDSIGHT_API_LLM_API_KEY"] = key


def page_date(text):
    """The page's own date, which Hindsight can store with its facts. Pages without one get None."""
    found = re.search(r"Date: (\w+) (\d{4})", text)
    return f"{found[2]}-{MONTHS.index(found[1]) + 1:02d}-01T00:00:00Z" if found else None


def wait_until_settled(client):
    """Wait for the background work that turns facts into beliefs."""
    quiet = 0
    while quiet < 3:
        stats = call(client, "stats")
        busy = stats.get("pending_operations", 0) + stats.get("pending_consolidation", 0)
        quiet = 0 if busy else quiet + 1
        time.sleep(5)
    return stats


def call(client, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(f"{client.url}/v1/default/banks/shop/{path}", data, {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=1800) as response:
        return json.load(response)


def remember(client):
    from datetime import datetime

    client.create_bank("shop", name="Lantern Street Books")
    began = time.monotonic()
    for page in PAGES:
        start = time.monotonic()
        text = (SHOP / page).read_text()
        date = page_date(text)
        when = datetime.fromisoformat(date.replace("Z", "+00:00")) if date else None
        for left in (2, 1, 0):
            try:
                client.retain("shop", text, timestamp=when, document_id=page)
                break
            except Exception as error:  # Gemma sometimes repeats itself until it hits the length limit
                print(f"       {page} failed ({type(error).__name__}), {left} tries left", flush=True)
                if not left:
                    raise
        print(f"{time.monotonic() - start:5.0f} s  {page}", flush=True)
    stats = wait_until_settled(client)
    print(f"\n{len(PAGES)} pages in {time.monotonic() - began:.0f} s, including the background work.")
    print(json.dumps(stats, indent=1))


def show(client):
    items = call(client, "memories/list?limit=200")["items"]
    for kind in sorted({item["fact_type"] for item in items}):
        group = [item for item in items if item["fact_type"] == kind]
        print(f"\n{kind.upper()} ({len(group)})")
        for item in group:
            extra = {k: item[k] for k in ("state", "proof_count", "occurred_start", "document_id") if item.get(k)}
            print(f"  - {item['text']}\n      {extra}")


def answer_from(model, question, context):
    body = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"The question is: `{question}`\nAnd here is the context: `{context}`"},
        ],
        "stream": False,
    }
    if os.environ["HINDSIGHT_API_LLM_PROVIDER"] == "openrouter":
        return answer_from_cloud(body)
    body["options"] = {"temperature": 0, "num_ctx": 8192}
    if model.startswith("gemma"):
        body["think"] = False
    request = urllib.request.Request("http://localhost:11434/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=900) as response:
        return json.load(response)["message"]["content"].strip()


def answer_from_cloud(body):
    """The same request, sent through OpenRouter with the same limits on where it may go."""
    body = {**body, "temperature": 0, **json.loads(os.environ["HINDSIGHT_API_LLM_EXTRA_BODY"])}
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {os.environ['HINDSIGHT_API_LLM_API_KEY']}"}
    url = f"{os.environ['HINDSIGHT_API_LLM_BASE_URL']}/chat/completions"
    with urllib.request.urlopen(urllib.request.Request(url, json.dumps(body).encode(), headers), timeout=180) as response:
        return json.load(response)["choices"][0]["message"]["content"].strip()


def dated(item):
    """The month of the page a fact came from. Pages without a date show the day they were loaded, so skip those."""
    day = str(item.mentioned_at or "")[:7]
    return f"[{day}] " if day and day < "2026-12" else ""


def ask(client, model, only=None):
    for question, right in [QUESTIONS[only - 1]] if only else QUESTIONS:
        print(f"\n{'=' * 90}\n{question}\nRight answer: {right}")
        start = time.monotonic()
        found = client.recall("shop", question).results
        # Each fact's own date goes with it, or the model can't tell an old rule from a new one
        context = "\n".join(f"{dated(item)}{item.text}" for item in found)
        print(f"\nSearch, then answer ({len(found)} facts): {answer_from(model, question, context)}  [{time.monotonic() - start:.0f} s]")
        for item in found:
            print(f"    {item.type}: {dated(item)}{item.text}")
        start = time.monotonic()
        print(f"\nHindsight is answering by itself (up to {ASK_LIMIT} s)...")
        try:
            print(f"\nHindsight answers by itself: {client.reflect('shop', question).text}  [{time.monotonic() - start:.0f} s]")
        except Exception as error:  # a small model may not manage its own search steps
            print(f"\nHindsight answers by itself: FAILED after {time.monotonic() - start:.0f} s, {type(error).__name__}: {str(error)[:300]}")


def main():
    parser = argparse.ArgumentParser(description="Watch how Hindsight remembers nine bookshop pages.")
    parser.add_argument("command", choices=["remember", "show", "ask"])
    parser.add_argument("--model", choices=MODELS, default="llama")
    parser.add_argument("--pages", type=int, metavar="N", help="with remember: load only the first N pages, for a quick try")
    parser.add_argument("--question", type=int, choices=range(1, len(QUESTIONS) + 1), help="with ask: only this question")
    args = parser.parse_args()
    sys.stdout.reconfigure(line_buffering=True)  # show progress straight away, even when writing to a log
    model = MODELS[args.model]
    cloud = args.model in CLOUD
    if not cloud:
        with urllib.request.urlopen("http://localhost:11434/api/tags", timeout=5) as response:
            if model not in response.read().decode():
                sys.exit(f"Ollama doesn't have {model}. See the setup in notes.md")
    load_settings(model, cloud)
    print(f"Model: {model}, " + ("in the cloud: pages and questions are sent to OpenRouter" if cloud else "on this machine"))
    folder = DATA / (args.model + ("-try" if args.pages else ""))
    if args.command == "remember" and folder.exists():
        sys.exit(f"{folder} already holds a memory. Delete that folder to start again.")
    folder.parent.mkdir(exist_ok=True)
    if args.pages:
        PAGES[:] = PAGES[: args.pages]

    from hindsight import HindsightClient, HindsightServer

    server = HindsightServer(
        db_url=f"pg0://lesson10-{folder.name}?data_dir={folder}",
        llm_provider=os.environ["HINDSIGHT_API_LLM_PROVIDER"],
        llm_model=model,
        llm_api_key=os.environ["HINDSIGHT_API_LLM_API_KEY"],
        llm_base_url=os.environ["HINDSIGHT_API_LLM_BASE_URL"],
        log_level="warning",
    )
    try:
        server.start(timeout=600)  # the first start downloads the search models
        client = HindsightClient(base_url=server.url, timeout=ASK_LIMIT if args.command == "ask" else 1800)
        client.url = server.url
        if args.command == "ask":
            ask(client, model, args.question)
        else:
            {"remember": remember, "show": show}[args.command](client)
    finally:
        server.stop(timeout=60)


if __name__ == "__main__":
    main()
