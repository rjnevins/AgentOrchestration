import argparse
import sys

import pytest

from src.cli.main import MAX_LOG_TAIL_LINES, cli, log_tail_limit


def run_cli(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["ao", *args])
    cli()


def test_logs_accepts_default_tail(monkeypatch, capsys):
    run_cli(monkeypatch, "logs", "agent-123")

    captured = capsys.readouterr()
    assert "Fetching logs for agent: agent-123" in captured.out


def test_logs_accepts_maximum_tail(monkeypatch, capsys):
    run_cli(
        monkeypatch,
        "logs",
        "agent-123",
        "--tail",
        str(MAX_LOG_TAIL_LINES),
    )

    captured = capsys.readouterr()
    assert "Fetching logs for agent: agent-123" in captured.out


def test_logs_rejects_oversized_tail(monkeypatch, capsys):
    with pytest.raises(SystemExit) as exc:
        run_cli(
            monkeypatch,
            "logs",
            "agent-123",
            "--tail",
            str(MAX_LOG_TAIL_LINES + 1),
        )

    captured = capsys.readouterr()
    assert exc.value.code == 2
    assert (
        f"tail must be between 1 and {MAX_LOG_TAIL_LINES} lines"
        in captured.err
    )


def test_logs_rejects_zero_tail(monkeypatch, capsys):
    with pytest.raises(SystemExit) as exc:
        run_cli(monkeypatch, "logs", "agent-123", "--tail", "0")

    captured = capsys.readouterr()
    assert exc.value.code == 2
    assert (
        f"tail must be between 1 and {MAX_LOG_TAIL_LINES} lines"
        in captured.err
    )


def test_log_tail_limit_requires_integer():
    with pytest.raises(argparse.ArgumentTypeError):
        log_tail_limit("many")
