"""The terminal chat."""

import argparse
import sys
from functools import partial
from pathlib import Path

try:
    import readline  # noqa: F401  makes the arrow keys work in input()
except ImportError:  # Windows
    pass

from openai import OpenAIError

from .agent import Agent, ModelError
from .permissions import approve_command, approve_edit, confirm
from .providers import DEFAULT, MODELS, SetupError, connect
from .tools import Toolbox


REMOVED = "That question was removed from the chat. Edits already saved, and commands already run, are not undone."


def say(text):
    """Print text, without control characters that a file could use to hide or change what we see."""
    print("".join(c if c.isprintable() or c in "\n\t" else "?" for c in text), flush=True)


def keep_going():
    return confirm("Continue?")


def chat(agent):
    while True:
        try:
            print()
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if question == "/bye":
            return
        if not question:
            continue
        try:
            say(f"\nAgent: {agent.ask(question)}")
        except (KeyboardInterrupt, EOFError):
            say(f"\nStopped. {REMOVED}")
        except (OpenAIError, ModelError) as error:
            say(f"\nThe model could not be reached: {error}\n{REMOVED}")


def main():
    parser = argparse.ArgumentParser(prog="open-agent", description="Chat with a model that can read and edit your files, and run commands.")
    parser.add_argument("folder", nargs="?", default=".", type=Path, help="the project folder (default: this one)")
    parser.add_argument("--model", choices=MODELS, default=DEFAULT, help=f"default: {DEFAULT}")
    args = parser.parse_args()
    if not args.folder.is_dir():
        sys.exit(f"There is no folder called {args.folder}.")

    model, toolbox = MODELS[args.model], Toolbox(args.folder, partial(approve_edit, say), partial(approve_command, say))
    try:
        client = connect(model)
    except SetupError as error:
        sys.exit(str(error))
    say(f"Model: {args.model} ({model.where})\nFolder: {toolbox.folder}\nType /bye to leave.")
    chat(Agent(client, model, toolbox, say, keep_going))
