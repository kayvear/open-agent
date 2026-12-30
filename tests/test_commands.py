import json
import shlex
import sys
import time
from types import SimpleNamespace

import pytest

from open_agent import commands
from open_agent.permissions import approve_command
from open_agent.tools import Toolbox


def python(code):
    return f"{shlex.quote(sys.executable)} -c {shlex.quote(code)}"


def run(folder, command, answer=True):
    """Ask for a command as the model would. Returns (outcome, text, commands shown to the user)."""
    asked = []
    box = Toolbox(folder, approve_command=lambda command: asked.append(command) or answer)
    function = SimpleNamespace(name="run_command", arguments=json.dumps({"command": command}))
    return *box.handle(SimpleNamespace(type="function", function=function)), asked


def test_runs_in_the_folder_after_a_yes(tmp_path):
    (tmp_path / "a.txt").write_text("hello")
    assert run(tmp_path, "cat a.txt") == ("ran, exit code 0", "Exit code: 0\nhello", ["cat a.txt"])


def test_runs_nothing_after_a_no(tmp_path):
    outcome, text, asked = run(tmp_path, "touch made.txt", answer=False)
    assert outcome == "refused by user" and "said no" in text and "ask the user" in text and asked == ["touch made.txt"]
    assert not (tmp_path / "made.txt").exists()


def test_nobody_to_ask_means_no(tmp_path):
    call = SimpleNamespace(name="run_command", arguments='{"command": "touch made.txt"}')
    assert Toolbox(tmp_path).handle(SimpleNamespace(type="function", function=call))[0] == "refused by user"
    assert not (tmp_path / "made.txt").exists()


def test_a_failure_returns_its_code_and_errors(tmp_path):
    outcome, text, _ = run(tmp_path, "echo broken >&2; exit 3")
    assert outcome == "ran, exit code 3" and "broken" in text


@pytest.mark.parametrize("command", ["", "  \n", "echo safe\r", "echo \x1b[2J", "echo \x00"])
def test_empty_or_hidden_text_is_never_offered(tmp_path, command):
    _, text, asked = run(tmp_path, command)
    assert text.startswith("Error:") and asked == []


def test_time_limit_stops_it_and_what_it_started(tmp_path, monkeypatch):
    monkeypatch.setattr(commands, "TIME_LIMIT", 0.5)
    began = time.monotonic()
    outcome, text, _ = run(tmp_path, "echo begun; (sleep 2; touch late.txt) & wait")
    assert outcome == "stopped" and "begun" in text and time.monotonic() - began < 1.8
    time.sleep(2)
    assert not (tmp_path / "late.txt").exists()


def test_background_work_ends_with_the_command(tmp_path):
    assert run(tmp_path, "(sleep 1; touch late.txt) >/dev/null 2>&1 &")[0] == "ran, exit code 0"
    time.sleep(1.5)
    assert not (tmp_path / "late.txt").exists()


def test_long_output_keeps_the_start_and_end(tmp_path):
    _, text, _ = run(tmp_path, python("print('first' + 'x' * 200_000 + 'last')"))
    assert "first" in text and text.endswith("last\n") and "[Shortened: 190010 bytes" in text and len(text) < 11_000


def test_output_at_the_limit_is_not_shortened(tmp_path):
    text = run(tmp_path, python("print('x' * 9_999)"))[1]
    assert text == "Exit code: 0\n" + "x" * 9_999 + "\n"


def test_does_not_pass_on_the_key(tmp_path, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "made-up-key")
    monkeypatch.setenv("OTHER", "visible")
    text = run(tmp_path, "env")[1]
    assert "OTHER=visible" in text and "made-up-key" not in text


def test_cannot_wait_for_typing(tmp_path):
    assert run(tmp_path, "cat")[1] == "Exit code: 0\n(No output.)"


@pytest.mark.parametrize("typed, expected", [("y", True), ("", False)])
def test_shows_the_whole_command(monkeypatch, typed, expected):
    monkeypatch.setattr("builtins.input", lambda prompt: typed)
    shown, command = [], "echo " + "x" * 1_000
    assert approve_command(shown.append, command) is expected
    assert command in shown[0]
