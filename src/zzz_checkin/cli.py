"""Setup, run, and scheduling commands for local ZZZ check-ins."""

import argparse
import getpass
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Callable, Dict, List, Optional

from .checkin import CheckInError, check_in
from .browser_session import BrowserSessionError, discover_profiles, run_browser_checkin, setup_browser_session
from .credentials import CredentialError, load_cookie, save_cookie


TASK_NAME = "ZZZ-HoYoLAB-Daily-Checkin"


def credential_root() -> Path:
    return Path(os.environ.get("APPDATA", str(Path.home()))) / "ZZZLocalCheckin"


def credential_path() -> Path:
    return credential_root() / "cookie.bin"


def account_path(name: str, root: Optional[Path] = None) -> Path:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
        raise ValueError("Account name may contain only letters, numbers, _ and -")
    base = root or credential_root()
    if name == "default":
        return base / "cookie.bin"
    return base / "accounts" / (name + ".bin")


def discover_account_paths(root: Optional[Path] = None) -> Dict[str, Path]:
    base = root or credential_root()
    accounts = {}
    legacy = base / "cookie.bin"
    if legacy.is_file():
        accounts["default"] = legacy
    account_dir = base / "accounts"
    if account_dir.is_dir():
        for path in sorted(account_dir.glob("*.bin")):
            accounts[path.stem] = path
    return accounts


def validate_time(value: str) -> str:
    if not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", value):
        raise ValueError("Time must use HH:mm, for example 08:05")
    return value


def build_task_command(time: str, python_exe: str, module_or_script: str, mode: str = "api") -> List[str]:
    command = "browser-run" if mode == "browser" else "run"
    return [
        "schtasks.exe", "/Create", "/TN", TASK_NAME, "/SC", "DAILY", "/ST", time,
        "/TR", '"{0}" -m zzz_checkin.cli {1}'.format(python_exe, command), "/F",
    ]


def build_missed_run_command() -> List[str]:
    """Enable Windows Task Scheduler's catch-up behavior for missed daily runs."""
    script = (
        "$task=Get-ScheduledTask -TaskName 'ZZZ-HoYoLAB-Daily-Checkin';"
        "$task.Settings.StartWhenAvailable=$true;"
        "Set-ScheduledTask -InputObject $task | Out-Null"
    )
    return ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script]


def read_cookie(reader: Optional[Callable[[str], str]] = None) -> str:
    """Read a session Cookie without echoing it to the terminal."""
    hidden_reader = reader or getpass.getpass
    return hidden_reader("Paste HoYoLAB Cookie: ").strip()


def _setup(_: argparse.Namespace) -> int:
    cookie = read_cookie()
    try:
        path = account_path(_.name)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    save_cookie(cookie, path)
    print("Cookie saved for account {0}.".format(_.name))
    return 0


def _run(_: argparse.Namespace) -> int:
    accounts = discover_account_paths()
    if _.name:
        try:
            accounts = {_.name: account_path(_.name)}
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 2
    if not accounts:
        print("No configured accounts. Run setup first.", file=sys.stderr)
        return 1

    failures = 0
    for name, path in accounts.items():
        try:
            result = check_in(load_cookie(path))
            print("{0}: {1}".format(name, result.message))
        except (CredentialError, CheckInError) as exc:
            print("{0}: Check-in failed: {1}".format(name, exc), file=sys.stderr)
            failures += 1
    return 1 if failures else 0


def _browser_setup(args: argparse.Namespace) -> int:
    try:
        setup_browser_session(args.name, credential_root())
    except (ValueError, BrowserSessionError) as exc:
        print("Browser setup failed: {0}".format(exc), file=sys.stderr)
        return 1
    print("Browser session saved for account {0}.".format(args.name))
    return 0


def _browser_run(args: argparse.Namespace) -> int:
    names = [args.name] if args.name else discover_profiles(credential_root())
    if not names:
        print("No browser sessions. Run browser-setup first.", file=sys.stderr)
        return 1
    failures = 0
    for name in names:
        try:
            result = run_browser_checkin(name, credential_root())
            print("{0}: {1}".format(name, result.message))
        except (ValueError, BrowserSessionError) as exc:
            print("{0}: Browser check-in failed: {1}".format(name, exc), file=sys.stderr)
            failures += 1
    return 1 if failures else 0


def _schedule(args: argparse.Namespace) -> int:
    try:
        time = validate_time(args.time)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    command = build_task_command(time, sys.executable, "zzz_checkin.cli", args.mode)
    subprocess.run(command, check=True)
    subprocess.run(build_missed_run_command(), check=True)
    print("Scheduled {0} daily at {1}; missed runs will start when available.".format(TASK_NAME, time))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Local ZZZ HoYoLAB daily check-in")
    commands = parser.add_subparsers(dest="command", required=True)
    setup = commands.add_parser("setup")
    setup.add_argument("--name", default="default", help="Account name, for example chrome-one")
    setup.set_defaults(func=_setup)
    run = commands.add_parser("run")
    run.add_argument("--name", help="Run only one named account")
    run.set_defaults(func=_run)
    browser_setup = commands.add_parser("browser-setup")
    browser_setup.add_argument("--name", default="default", help="Isolated browser session name")
    browser_setup.set_defaults(func=_browser_setup)
    browser_run = commands.add_parser("browser-run")
    browser_run.add_argument("--name", help="Run only one browser session")
    browser_run.set_defaults(func=_browser_run)
    schedule = commands.add_parser("schedule")
    schedule.add_argument("--time", default="08:05")
    schedule.add_argument("--mode", choices=["api", "browser"], default="api")
    schedule.set_defaults(func=_schedule)
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
