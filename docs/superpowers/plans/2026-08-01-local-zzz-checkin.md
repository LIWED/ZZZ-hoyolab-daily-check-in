# Local ZZZ Daily Check-in Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Windows-local Python tool that signs in to the HoYoLAB Zenless Zone Zero daily event using a locally protected session cookie and schedules itself once per day.

**Architecture:** `checkin.py` owns endpoint calls and result parsing; `credentials.py` encrypts the cookie with Windows DPAPI for the current Windows user; `cli.py` provides setup, run, and scheduling commands. A small PowerShell wrapper launches the installed interpreter from Task Scheduler. No cookie is written to logs or committed to the repository.

**Tech Stack:** Python 3.8+, standard library, `requests`, `pywin32`, `pytest`, Windows Task Scheduler (`schtasks.exe`).

## Global Constraints

- Run only on the local Windows account; do not use GitHub Actions or external schedulers.
- Store the HoYoLAB cookie with current-user Windows DPAPI; never print it or add it to source control.
- Schedule at 08:05 Asia/Shanghai by default, with a user-selectable `HH:mm` local time.
- Treat HoYoLAB responses as untrusted; show status and message only.
- Keep project status, changelog, and bug notes under `docs/` concise.

---

### Task 1: Project shell and credential storage

**Files:**
- Create: `src/zzz_checkin/credentials.py`
- Create: `src/zzz_checkin/__init__.py`
- Create: `tests/test_credentials.py`
- Create: `pyproject.toml`

**Interfaces:**
- Produces: `save_cookie(cookie: str, path: Path) -> None`, `load_cookie(path: Path) -> str`.

- [x] Write failing tests for DPAPI round-trip and missing credential file.
- [x] Run `pytest tests/test_credentials.py -v` and verify failures are caused by missing module.
- [x] Implement current-user DPAPI save/load with restrictive file permissions where supported.
- [x] Re-run `pytest tests/test_credentials.py -v` and verify pass.

### Task 2: HoYoLAB check-in client

**Files:**
- Create: `src/zzz_checkin/checkin.py`
- Create: `tests/test_checkin.py`

**Interfaces:**
- Consumes: `load_cookie(path: Path) -> str`.
- Produces: `check_in(cookie: str, request: Callable[..., ResponseLike] = requests.request) -> CheckInResult`.

- [x] Write failing tests for an unclaimed reward, an already-claimed reward, and a non-zero API response.
- [x] Run `pytest tests/test_checkin.py -v` and verify failures are caused by missing module.
- [x] Implement the ZZZ info and sign requests with fixed HTTPS endpoint and timeout; do not follow cross-host redirects.
- [x] Re-run `pytest tests/test_checkin.py -v` and verify pass.

### Task 3: Command-line setup and local scheduling

**Files:**
- Create: `src/zzz_checkin/cli.py`
- Create: `scripts/install-task.ps1`
- Create: `tests/test_cli.py`

**Interfaces:**
- Consumes: `save_cookie`, `load_cookie`, `check_in`.
- Produces: `python -m zzz_checkin.cli setup`, `run`, and `schedule --time HH:mm`.

- [x] Write failing tests for time validation and the task creation command.
- [x] Run `pytest tests/test_cli.py -v` and verify failures are caused by missing module.
- [x] Implement CLI commands and a PowerShell wrapper that creates/replaces only `ZZZ-HoYoLAB-Daily-Checkin` for the current user.
- [x] Re-run `pytest tests/test_cli.py -v` and verify pass.

### Task 4: Documentation and end-to-end dry-run verification

**Files:**
- Create: `README.md`
- Create: `docs/PROJECT.md`
- Create: `docs/CHANGELOG.md`
- Create: `docs/BUGS.md`

- [x] Document setup without including a real Cookie.
- [x] Run the full test suite and `python -m zzz_checkin.cli --help`.
- [x] Record verified scope, version 0.1.0, and known limitations.

### Task 5: Isolated browser-session mode

**Files:**
- Create: `src/zzz_checkin/browser_session.py`
- Create: `tests/test_browser_session.py`
- Modify: `src/zzz_checkin/cli.py`, `pyproject.toml`, `README.md`, `docs/PROJECT.md`, `docs/CHANGELOG.md`, `docs/BUGS.md`

- [x] Add isolated persistent Chromium profile paths that never read the user's normal Chrome profile.
- [x] Add `browser-setup`, `browser-run`, and `schedule --mode browser` commands.
- [x] Install the Python 3.8-compatible Playwright runtime and Chromium.
- [x] Verify unit tests and a local headless Chromium smoke test.
