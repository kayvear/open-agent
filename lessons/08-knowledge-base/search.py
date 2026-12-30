"""Lesson 8, M2: find the pages closest in meaning to a question, with a small model on this Mac.

Run from the project folder, after `ollama pull embeddinggemma`:
  uv run lessons/08-knowledge-base/search.py "a guest wants their money back"

EmbeddingGemma turns each page into 768 numbers that stand for its meaning. Texts with similar meanings
get similar numbers, so we turn the question into numbers too and pick the closest pages.
Nothing leaves this Mac.
"""

import argparse
import json
import math
import sys
import urllib.error
import urllib.request
from pathlib import Path

FOLDER = Path(__file__).parent
URL = "http://localhost:11434/api/embed"
MODEL = "embeddinggemma"
TOP = 5


class SearchError(Exception):
    """Ollama or the search model isn't ready."""


def embed(texts):
    """Return one list of numbers for each text."""
    body = json.dumps({"model": MODEL, "input": texts}).encode()
    request = urllib.request.Request(URL, body, {"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            return json.load(response)["embeddings"]
    except urllib.error.HTTPError as error:
        raise SearchError(f"Ollama said: {error.read().decode(errors='replace')}\nIf the model is missing, run: ollama pull {MODEL}")
    except OSError as error:
        raise SearchError(f"Couldn't reach Ollama ({error}). Start it with: brew services start ollama")


def closeness(a, b):
    """Cosine similarity: 1 means the same direction, near 0 means unrelated."""
    return sum(x * y for x, y in zip(a, b)) / (math.hypot(*a) * math.hypot(*b))


class Search:
    """Every page in a folder, as numbers. The index isn't included."""

    def __init__(self, folder):
        self.paths = [p.relative_to(folder).as_posix() for p in sorted(folder.rglob("*.md")) if p.name != "index.md"]
        texts = []
        for path in self.paths:
            title, _, rest = (folder / path).read_text().partition("\n")
            texts.append(f"title: {title.removeprefix('# ')} | text: {rest.strip()}")  # the form this model was trained on
        self.numbers = [n for i in range(0, len(texts), 50) for n in embed(texts[i : i + 50])]

    def find(self, question, top=TOP):
        """Return the closest pages as (closeness, path), best first."""
        [wanted] = embed([f"task: search result | query: {question}"])
        return sorted(((closeness(wanted, n), p) for n, p in zip(self.numbers, self.paths)), reverse=True)[:top]


def main():
    parser = argparse.ArgumentParser(description="Find the pages closest in meaning to a question.")
    parser.add_argument("question")
    args = parser.parse_args()
    try:
        for score, path in Search(FOLDER / "shop-large").find(args.question):
            print(f"{score:.2f}  {path}")
    except SearchError as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main()
