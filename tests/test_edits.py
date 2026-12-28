import json
from types import SimpleNamespace

import pytest

from open_agent.permissions import approve_edit, confirm, show_change
from open_agent.tools import Toolbox


class Desk:
    """A folder, and a user who gives the same answer to every edit."""

    def __init__(self, folder, answer=True):
        self.folder, self.answer, self.asked = folder, answer, []
        self.box = Toolbox(folder, self.approve)

    def approve(self, path, before, after):
        self.asked.append((path, before, after))
        return self.answer

    def edit(self, path, old, new):
        arguments = json.dumps({"path": path, "old_text": old, "new_text": new})
        return self.box.handle(
            SimpleNamespace(type="function", function=SimpleNamespace(name="edit_file", arguments=arguments))
        )


@pytest.fixture
def folder(tmp_path):
    folder = tmp_path / "project"
    folder.mkdir()
    (folder / "a.py").write_text("x = 1\ny = 1\n")
    (tmp_path / "outside.txt").write_text("private")
    return folder


def test_edits_after_a_yes(folder):
    desk = Desk(folder)
    assert desk.edit("a.py", "x = 1", "x = 2")[0] == "edited"
    assert (folder / "a.py").read_text() == "x = 2\ny = 1\n"
    assert desk.asked == [("a.py", "x = 1\ny = 1\n", "x = 2\ny = 1\n")]


def test_creates_a_file_after_a_yes(folder):
    assert Desk(folder).edit("new/b.py", "", "z = 3\n")[0] == "created"
    assert (folder / "new" / "b.py").read_text() == "z = 3\n"


def test_changes_nothing_after_a_no(folder):
    desk = Desk(folder, answer=False)
    assert desk.edit("a.py", "x = 1", "x = 2")[0] == "refused by user"
    assert desk.edit("new/b.py", "", "z")[0] == "refused by user"
    assert (folder / "a.py").read_text() == "x = 1\ny = 1\n"
    assert not (folder / "new").exists()


@pytest.mark.parametrize(
    "path, old, new, problem",
    [
        ("a.py", "x = 9", "x = 2", "not in"),
        ("a.py", "= 1", "= 2", "more than once"),
        ("a.py", "x = 1", "x = 1", "the same"),
        ("a.py", "", "z", "already exists"),
        ("missing.py", "x", "z", "no file"),
        (".", "", "z", "not a file"),
    ],
)
def test_bad_edits_are_not_shown_to_the_user(folder, path, old, new, problem):
    desk = Desk(folder)
    outcome, text = desk.edit(path, old, new)
    assert outcome == "error" and problem in text and not desk.asked


@pytest.mark.parametrize("path", ["../outside.txt", "link.txt", "../new.txt", ".env", "sub/.env.local", ".git/hooks/pre-commit"])
def test_refuses_places_it_may_not_edit(folder, path):
    (folder / "link.txt").symlink_to(folder.parent / "outside.txt")
    desk = Desk(folder)
    assert desk.edit(path, "", "bad")[0] == "refused" and not desk.asked
    assert (folder.parent / "outside.txt").read_text() == "private"
    assert not (folder.parent / "new.txt").exists()


def test_stops_if_the_file_changed_while_deciding(folder):
    desk = Desk(folder)

    def slow_yes(path, before, after):
        (folder / "a.py").write_text("x = 1\nmy own edit\n")
        return True

    desk.box.approve = slow_yes
    assert desk.edit("a.py", "x = 1", "x = 2")[0] == "error"
    assert (folder / "a.py").read_text() == "x = 1\nmy own edit\n"


def test_keeps_windows_line_endings(folder):
    (folder / "w.txt").write_bytes(b"one\r\ntwo\r\n")
    Desk(folder).edit("w.txt", "one\ntwo", "one\n2")
    assert (folder / "w.txt").read_bytes() == b"one\r\n2\r\n"


def test_shows_the_change():
    text = show_change("a.py", "x = 1\ny = 1\n", "x = 2\ny = 1\n")
    assert "a.py" in text and "-x = 1" in text and "+x = 2" in text
    assert "+z = 3" in show_change("b.py", None, "z = 3")
    assert "-" in show_change("a.py", "x\n", "x").split("\n", 1)[1]  # even a lost final newline


@pytest.mark.parametrize("typed, expected", [("y", True), (" YES ", True), ("", False), ("n", False), ("yep", False)])
def test_only_y_or_yes_approves(monkeypatch, typed, expected):
    monkeypatch.setattr("builtins.input", lambda prompt: typed)
    assert confirm("Sure?") is expected
    shown = []
    assert approve_edit(shown.append, "a.py", "x", "y") is expected
    assert "a.py" in shown[0]
