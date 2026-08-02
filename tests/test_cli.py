import argparse

import pytest

from zzz_checkin import cli
from zzz_checkin.cli import (
    account_path,
    build_missed_run_command,
    build_task_command,
    discover_account_paths,
    read_cookie,
    validate_time,
)


def test_validate_time_accepts_24_hour_clock() -> None:
    """Removing strict validation could create an unusable scheduled task."""
    assert validate_time("08:05") == "08:05"


def test_validate_time_rejects_invalid_clock() -> None:
    with pytest.raises(ValueError):
        validate_time("25:99")


def test_task_command_uses_current_user_task_name() -> None:
    """Changing task scope could register a privileged system-wide task."""
    command = build_task_command("08:05", "C:\\Python\\python.exe", "C:\\app\\run-checkin.py")

    assert command[:3] == ["schtasks.exe", "/Create", "/TN"]
    assert "ZZZ-HoYoLAB-Daily-Checkin" in command
    assert "/SC" in command and "DAILY" in command
    assert "/RU" not in command


def test_browser_task_command_runs_browser_mode() -> None:
    command = build_task_command(
        "08:05", "C:\\Python\\python.exe", "C:\\app\\run-checkin.py", mode="browser"
    )

    assert "browser-run" in command[command.index("/TR") + 1]


def test_missed_run_command_enables_start_when_available() -> None:
    """A computer that was off at the scheduled time must run the task after login."""
    command = build_missed_run_command()

    assert command[:4] == ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command"]
    assert "StartWhenAvailable=$true" in command[4]
    assert "ZZZ-HoYoLAB-Daily-Checkin" in command[4]


def test_schedule_enables_catch_up_after_creating_task(monkeypatch) -> None:
    """Creating the daily task must also persist its missed-run setting."""
    commands = []

    def fake_run(command, check):
        assert check is True
        commands.append(command)

    monkeypatch.setattr(cli.subprocess, "run", fake_run)

    assert cli._schedule(argparse.Namespace(time="08:05", mode="browser")) == 0
    assert len(commands) == 2
    assert commands[1] == build_missed_run_command()


def test_read_cookie_strips_hidden_input() -> None:
    """Replacing hidden input with input() would expose the Cookie in the terminal."""
    prompts = []

    def hidden_reader(prompt: str) -> str:
        prompts.append(prompt)
        return "  ltoken=secret  "

    assert read_cookie(hidden_reader) == "ltoken=secret"
    assert prompts == ["Paste HoYoLAB Cookie: "]


def test_discover_account_paths_keeps_legacy_and_named_accounts(tmp_path) -> None:
    """Dropping an account file would silently skip a configured HoYoLAB account."""
    (tmp_path / "cookie.bin").write_bytes(b"legacy")
    account_path("chrome-two", tmp_path).parent.mkdir(parents=True)
    account_path("chrome-two", tmp_path).write_bytes(b"second")

    accounts = discover_account_paths(tmp_path)

    assert list(accounts) == ["default", "chrome-two"]


def test_account_path_rejects_unsafe_account_name(tmp_path) -> None:
    with pytest.raises(ValueError):
        account_path("../outside", tmp_path)
