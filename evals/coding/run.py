"""Give the agent the coding tasks, then score what it did. You still approve every edit and command.

uv run --env-file .env evals/coding/run.py              all five, with Gemma 31B
uv run --env-file .env evals/coding/run.py 3 4 --model ergo
"""

import argparse
import difflib
import json
import shlex
import shutil
import sys
import tempfile
from datetime import datetime
from functools import partial
from pathlib import Path

from openai import OpenAIError

from open_agent import cli, commands
from open_agent.agent import Agent, ModelError
from open_agent.permissions import approve_command, approve_edit
from open_agent.providers import DEFAULT, MODELS, SetupError, connect
from open_agent.tools import SKIP, Toolbox

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
TASKS = {path.name[0]: path for path in sorted((HERE / "tasks").iterdir()) if path.is_dir()}
PASSED = "ALL CHECKS PASSED"  # the last line of a check that passed
READ_ANSWER = {"5"}  # code can't tell whether the explanation is right
FENCE = "~" * 8


class CountingAgent(Agent):
    steps = tokens = 0

    def call_model(self):
        message, tokens, cut_off = super().call_model()
        self.steps += 1
        self.tokens += tokens if isinstance(tokens, int) else 0
        return message, tokens, cut_off


def check(task, project):
    """Run the hidden check. Returns (passed, its output)."""
    parts = [sys.executable, "-B", HERE / "checks" / f"{task.name}.py", project, task / "project"]
    code, output = commands.run(shlex.join(map(str, parts)), project.parent)
    return code == 0 and output.rstrip().endswith(PASSED), output


def files_in(folder):
    found = {}
    for path in sorted(folder.rglob("*")):
        name = path.relative_to(folder)
        if path.is_file() and not SKIP & set(name.parts):
            found[name.as_posix()] = path.read_text(encoding="utf-8", errors="replace").splitlines()
    return found


def changes(before, after):
    """Everything that differs between two folders."""
    old, new, lines = files_in(before), files_in(after), []
    for name in sorted(old.keys() | new.keys()):
        lines += difflib.unified_diff(old.get(name, []), new.get(name, []), f"before/{name}", f"after/{name}", lineterm="")
    return "\n".join(lines) or "Nothing changed."


def run_task(number, model_name, client):
    """Run one task on a fresh copy, score it and save it. Returns (result, steps, tokens, saved file, stopped)."""
    task, shown = TASKS[number], []
    question = (task / "question.txt").read_text().strip()

    def say(text):
        shown.append(text)
        cli.say(text)

    with tempfile.TemporaryDirectory() as place:
        project = Path(place) / "bookshop"  # the model sees this name, so it gives nothing away
        shutil.copytree(task / "project", project, ignore=shutil.ignore_patterns(*SKIP))
        toolbox = Toolbox(project, partial(approve_edit, say), partial(approve_command, say))
        agent = CountingAgent(client, MODELS[model_name], toolbox, say, cli.keep_going)
        say(f"\n===== Task {task.name} with {model_name} =====\nYou: {question}")
        stopped = False
        try:
            answer = agent.ask(question)
        except (KeyboardInterrupt, EOFError):
            answer, stopped = "(You stopped this run.)", True
        say(f"\nAgent: {answer}")
        passed, output = check(task, project)
        diff = changes(task / "project", project)

    result = "stopped" if stopped else "pass" if passed else "fail"
    if result == "pass" and number in READ_ANSWER:
        result = "pass if the answer says nothing is wrong"
    now = datetime.now()
    RESULTS.mkdir(exist_ok=True)
    saved = RESULTS / f"{task.name}-{model_name}-{now:%Y%m%d-%H%M%S}.md"
    parts = {
        "Answer": answer,
        "Changes": diff,
        "Hidden check": output,
        "What you saw": "\n".join(shown),
        "Full chat": json.dumps(agent.messages, indent=2, ensure_ascii=False),
    }
    head = (
        f"# {task.name}: {model_name}\n\n- **Result:** {result}\n- **Date:** {now:%Y-%m-%d}\n- **Model:** {MODELS[model_name].id}\n"
        f"- **Steps:** {agent.steps}\n- **Tokens sent, all steps:** {agent.tokens}\n"
    )
    body = "".join(f"\n## {title}\n\n{FENCE}text\n{text}\n{FENCE}\n" for title, text in parts.items())
    saved.write_text(head + body, encoding="utf-8")
    return result, agent.steps, agent.tokens, saved, stopped


def main():
    parser = argparse.ArgumentParser(description="Score a model on the coding tasks.")
    parser.add_argument("tasks", nargs="*", metavar="TASK", help="task numbers, 1 to 5 (default: all)")
    parser.add_argument("--model", choices=MODELS, default=DEFAULT, help=f"default: {DEFAULT}")
    args = parser.parse_args()
    numbers = args.tasks or list(TASKS)
    if unknown := [n for n in numbers if n not in TASKS]:
        parser.error(f"there is no task {', '.join(unknown)}. Choose from {', '.join(TASKS)}.")
    try:
        client = connect(MODELS[args.model])
    except SetupError as error:
        sys.exit(str(error))

    rows = []
    for number in numbers:
        try:
            result, steps, tokens, saved, stopped = run_task(number, args.model, client)
        except (OpenAIError, ModelError) as error:  # not the model's fault, so not scored
            cli.say(f"\nThe model could not be reached, so task {number} wasn't scored: {error}")
            break
        rows.append(f"{TASKS[number].name:<16} {steps:>2} steps {tokens:>7} tokens  {result}")
        cli.say(f"\nResult: {result}\nSaved: {saved.relative_to(HERE)}")
        if stopped:
            break
    cli.say(f"\n===== {args.model} =====\n" + ("\n".join(rows) or "Nothing was scored."))
    if left := numbers[len(rows) :]:
        cli.say(f"Not run: {' '.join(left)}")


if __name__ == "__main__":
    main()
