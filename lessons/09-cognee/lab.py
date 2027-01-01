# /// script
# requires-python = ">=3.10,<3.15"
# dependencies = ["cognee==1.6.21"]
# ///
"""Lesson 9: watch how Cognee remembers nine bookshop pages.

Run from the project folder, in this order:
  uv run --script lessons/09-cognee/lab.py remember   load the pages: Llama draws the map, EmbeddingGemma indexes it
  uv run --script lessons/09-cognee/lab.py graph      print the map, and save a picture of it
  uv run --script lessons/09-cognee/lab.py ask        ask four questions, with plain search and with the map
  uv run --script lessons/09-cognee/lab.py tidy       let Cognee look for facts that disagree, then run ask again
Everything runs on this Mac, with Llama 3.1 8B.

Add --model gemma31 to use Gemma 31B in the cloud, with its own memory. This sends the made-up pages, facts and
questions to OpenRouter, which may only use Amazon Bedrock. It needs the key, so start with: uv run --env-file .env --script
Add --top N to ask, to change how many passages each search gets.
"""

import argparse
import asyncio
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHOP = HERE.parent / "08-knowledge-base" / "shop"
DATA = HERE / "data"  # Cognee's databases, and the picture
DATASET = "shop"
TOP = 3  # passages per search, unless --top says otherwise. With only nine pages, more would hand over most of them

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
# The first three are from lesson 8. Each has the right answer and where it comes from
QUESTIONS = [
    ("We've sold 80 tickets for Nora Vale's next event. How many of the books should we order? Give a number.",
     "80: Nora Vale writes for children, and the July 2026 rule is one book per ticket"),
    ("Hillside Primary wants Brightwater reading books for the start of term. How many weeks ahead should we order? Give a number.",
     "5: the lesson from the late delivery in October 2025"),
    ("Hillside Primary is ordering 60 copies of one book. What discount do they get, as a percentage?",
     "15: the March 2026 rule for 50 copies or more"),
    # Added after the first run: 80 was right for Nora Vale even when only the replaced rule was found. Here it's wrong.
    ("We've sold 80 tickets for an evening event for adults. How many of the books should we order? Give a number.",
     "40: the April 2026 rule, one book for every two tickets, still applies to adults"),
]

def load_settings(model):
    """Cognee reads its settings when it is imported, so this runs first."""
    data = DATA
    if model == "gemma31":
        key = os.environ.get("OPENROUTER_API_KEY")
        if not key:
            sys.exit("No OpenRouter key found. Put it in .env and add --env-file .env after 'uv run'.")
        os.environ["LLM_API_KEY"] = key
        data = DATA / "gemma31"
    os.environ["COGNEE_ENV_FILE"] = str(HERE / ("settings-cloud.env" if model == "gemma31" else "settings.env"))
    os.environ["SYSTEM_ROOT_DIRECTORY"] = str(data / "system")
    os.environ["DATA_ROOT_DIRECTORY"] = str(data / "files")
    if model == "gemma31":
        import litellm

        # Cognee only asks for a strict format if LiteLLM lists the model as supporting one, and it doesn't list this one.
        # Without it, Gemma answered most pages with an empty {}, and Cognee saved those as pages with no facts.
        litellm.register_model({"openrouter/google/gemma-4-31b-it": {"supports_response_schema": True, "litellm_provider": "openrouter", "mode": "chat"}})
    return data


async def the_map():
    """Return the things and links in the map, without Cognee's own bookkeeping."""
    from cognee.api.v1.visualize.visualize import visualize_graph_json

    graph = await visualize_graph_json(dataset=DATASET, full=True)
    things = {n["id"]: n for n in graph["nodes"] if n["type"] in ("Entity", "Timestamp", "FactConflict")}
    links = [(l["source"], l["relation"], l["target"], l["edge_info"]) for l in graph["links"] if l["source"] in things and l["target"] in things]
    return graph, things, links


async def remember(pages):
    import cognee

    await cognee.forget(everything=True)
    began = time.monotonic()
    for page in pages:
        start = time.monotonic()
        # Tidying is a separate command here, so we can see what it changes.
        await cognee.remember(str(SHOP / page), dataset_name=DATASET, self_improvement=False)
        print(f"{time.monotonic() - start:5.0f} s  {page}", flush=True)
    _, things, links = await the_map()
    print(f"\n{len(pages)} pages in {time.monotonic() - began:.0f} s. The map has {len(things)} things and {len(links)} links.")


async def graph():
    from cognee import visualize_graph

    _, things, links = await the_map()
    print("THINGS")
    for thing in sorted(things.values(), key=lambda t: t["name"]):
        print(f"  {thing['name']}: {thing.get('description') or thing['type']}")
    print("\nLINKS")
    for source, relation, target, info in sorted(links, key=lambda l: things[l[0]]["name"]):
        marks = ", ".join(mark["status"] for mark in info.get("conflict_marks") or [])  # added by tidy
        print(f"  {things[source]['name']} -> {relation} -> {things[target]['name']}{f'  [{marks}]' if marks else ''}")
        print(f"      {info.get('edge_text') or ''}")  # the sentence the model kept with the link
    picture = FOLDER / "map.html"
    await visualize_graph(str(picture), dataset=DATASET, full=True)
    print(f"\nPicture: open {picture.relative_to(Path.cwd()) if picture.is_relative_to(Path.cwd()) else picture}")


async def tidy():
    import cognee

    start = time.monotonic()
    result = await cognee.improve(dataset=DATASET, review_conflicts=True, build_global_context_index=False)
    [review] = [stage for stage in result.stages if stage.stage == "review_conflicts"]
    print(f"Took {time.monotonic() - start:.0f} s. Review: {review.status} {review.reason or review.error or ''}")
    _, things, _ = await the_map()
    found = [t for t in things.values() if t["type"] == "FactConflict"]
    print(f"\nDisagreements found: {len(found)}")
    for conflict in found:
        print(f"  {conflict.get('text') or conflict['name']}")


async def ask():
    import cognee
    from cognee import SearchType

    starts = {page: "\n".join((SHOP / page).read_text().split("\n")[:2]) for page in PAGES}  # a title and the line below it
    for question, right in QUESTIONS:
        print(f"\n{'=' * 90}\n{question}\nRight answer: {right}")
        for label, kind in (("Plain search", SearchType.RAG_COMPLETION), ("With the map", SearchType.GRAPH_COMPLETION)):
            options = {"query_type": kind, "datasets": [DATASET], "top_k": ARGS.top}
            start = time.monotonic()
            answer = await cognee.recall(question, **options)
            took = time.monotonic() - start
            found = await cognee.recall(question, only_context=True, **options)  # what the model was given
            context = "\n".join(entry.text for entry in found)
            pages = [page for page, start in starts.items() if start in context]
            print(f"\n{label} ({took:.0f} s): {' '.join(entry.text for entry in answer)}")
            print(f"  Pages it was given: {', '.join(pages) or 'none in full'}")
            if ARGS.context:
                print("  " + context.replace("\n", "\n  "))


def check_models(model):
    try:
        with urllib.request.urlopen("http://localhost:11434/api/tags", timeout=5) as response:
            ready = response.read().decode()
    except (urllib.error.URLError, OSError):
        sys.exit("Couldn't reach Ollama. Start it with: brew services start ollama")
    if model == "llama" and "llama3.1:8b-8k" not in ready:
        sys.exit("Run: ollama pull llama3.1:8b && ollama create llama3.1:8b-8k -f lessons/09-cognee/Modelfile")
    if "embeddinggemma" not in ready:
        sys.exit("Run: ollama pull embeddinggemma")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Watch how Cognee remembers nine bookshop pages.")
    parser.add_argument("command", choices=["remember", "graph", "ask", "tidy"])
    parser.add_argument("--pages", type=int, metavar="N", help="with remember: load only the last N pages, for a quick try")
    parser.add_argument("--context", action="store_true", help="with ask: also show the text the model was given")
    parser.add_argument("--model", choices=["llama", "gemma31"], default="llama")
    parser.add_argument("--top", type=int, default=TOP, metavar="N", help=f"with ask: passages per search (default {TOP})")
    ARGS = parser.parse_args()
    check_models(ARGS.model)
    FOLDER = load_settings(ARGS.model)
    print("Model: " + ("Gemma 31B in the cloud. Pages and questions are sent to OpenRouter" if ARGS.model == "gemma31" else "Llama 3.1 8B on this Mac"))
    if ARGS.command == "remember":
        asyncio.run(remember(PAGES[-ARGS.pages :] if ARGS.pages else PAGES))
    else:
        asyncio.run({"graph": graph, "ask": ask, "tidy": tidy}[ARGS.command]())
