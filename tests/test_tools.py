from types import SimpleNamespace

import pytest

from open_agent import tools
from open_agent.tools import Toolbox


def ask_for(box, name, arguments="{}"):
    return box.handle(SimpleNamespace(type="function", function=SimpleNamespace(name=name, arguments=arguments)))


@pytest.fixture
def project(tmp_path):
    folder = tmp_path / "project"
    (folder / "src").mkdir(parents=True)
    (folder / "src" / "main.py").write_text("print('hi')")
    (folder / ".env").write_text("KEY=private")
    (folder / ".env.example").write_text("KEY=")
    (tmp_path / "secret.txt").write_text("private")
    (tmp_path / "project-2").mkdir()
    (tmp_path / "project-2" / "secret.txt").write_text("private")
    return folder


def test_lists_files_and_says_env_is_hidden(project):
    outcome, text = ask_for(Toolbox(project), "list_files")
    lines = text.splitlines()
    assert outcome == "listed" and lines[:2] == [".env.example", "src/main.py"]
    assert lines[2].startswith("[Hidden: 1 .env file")
    assert "only the project folder" in lines[3]


def test_says_nothing_is_hidden_when_nothing_is(project):
    (project / ".env").unlink()
    assert "Hidden" not in ask_for(Toolbox(project), "list_files")[1]


def test_reads_a_file(project):
    assert ask_for(Toolbox(project), "read_file", '{"path": "src/main.py"}') == ("read", "print('hi')")


@pytest.mark.parametrize("path", ["../secret.txt", "src/../../secret.txt", "../project-2/secret.txt", "/etc/hosts", "link.txt"])
def test_refuses_files_outside_the_folder(project, path):
    (project / "link.txt").symlink_to(project.parent / "secret.txt")
    outcome, text = ask_for(Toolbox(project), "read_file", f'{{"path": "{path}"}}')
    assert outcome == "refused" and "private" not in text


@pytest.mark.parametrize("path", [".env", ".ENV", "src/../.env", ".env.local", "settings.txt"])
def test_refuses_env_files(project, path):
    (project / "settings.txt").symlink_to(project / ".env")
    outcome, text = ask_for(Toolbox(project), "read_file", f'{{"path": "{path}"}}')
    assert outcome == "refused" and "private" not in text


@pytest.mark.parametrize(
    "name, arguments",
    [
        ("delete_file", "{}"),
        ("read_file", "{}"),
        ("read_file", "not json"),
        ("read_file", '{"path": 5}'),
        ("read_file", '{"path": "a.txt", "extra": 1}'),
        ("list_files", '{"path": "/"}'),
    ],
)
def test_badly_formed_requests(project, name, arguments):
    outcome, text = ask_for(Toolbox(project), name, arguments)
    assert outcome == "bad request" and text.startswith("Error:")


def test_missing_folder_and_binary_files(project):
    (project / "photo.png").write_bytes(b"\x89PNG\xff\xfe")
    for path in ["nope.txt", "src", "photo.png", "bad\\u0000name"]:
        assert ask_for(Toolbox(project), "read_file", f'{{"path": "{path}"}}')[0] == "error"


def test_says_when_text_was_shortened(project, monkeypatch):
    monkeypatch.setattr(tools, "MAX_CHARS", 5)
    outcome, text = ask_for(Toolbox(project), "read_file", '{"path": "src/main.py"}')
    assert outcome == "read, shortened" and text.startswith("print\n[Shortened")


def test_says_when_a_listing_was_shortened(project, monkeypatch):
    monkeypatch.setattr(tools, "MAX_FILES", 1)
    assert "[Shortened" in ask_for(Toolbox(project), "list_files")[1]
