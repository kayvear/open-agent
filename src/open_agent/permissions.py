"""Shows what the agent wants to change or run, and asks the user."""

import difflib
import sys

try:
    import termios
except ImportError:  # Windows
    termios = None


def confirm(question):
    """Only y or yes counts as yes."""
    if termios and sys.stdin.isatty():
        termios.tcflush(sys.stdin, termios.TCIFLUSH)  # drop keys typed before the question appeared
    return input(f"{question} [y/N] ").strip().lower() in {"y", "yes"}


def show_change(path, before, after):
    """The whole change, as lines marked - (removed) and + (added). before is None for a new file."""
    if before is None:
        return "\n".join([f"New file: {path}", *(f"+{line}" for line in after.split("\n"))])
    lines = difflib.unified_diff(before.split("\n"), after.split("\n"), lineterm="", n=3)
    return "\n".join([f"Change to: {path}", *list(lines)[2:]])  # the first two lines are empty file names


def approve_edit(say, path, before, after):
    say(f"\n{show_change(path, before, after)}\n")
    return confirm("Make this change?")


def approve_command(say, command):
    say(f"\nCommand to run:\n\n{command}\n\nCheck it before you say yes: commands aren't limited to this folder.")
    return confirm("Run this command?")
