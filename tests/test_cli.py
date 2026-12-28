import sys

import pytest

from open_agent import cli


def test_hides_control_characters(capsys):
    cli.say("safe\x1b[2Jtext\nnext")
    assert capsys.readouterr().out == "safe?[2Jtext\nnext\n"


def test_cloud_model_needs_a_key(monkeypatch, tmp_path):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.setattr(sys, "argv", ["open-agent", str(tmp_path)])
    with pytest.raises(SystemExit, match="No OpenRouter key"):
        cli.main()


def test_local_model_needs_no_key(monkeypatch, tmp_path, capsys):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.setattr(sys, "argv", ["open-agent", str(tmp_path), "--model", "gemma12"])
    monkeypatch.setattr("builtins.input", lambda prompt="": "/bye")
    cli.main()
    assert "on this machine" in capsys.readouterr().out
