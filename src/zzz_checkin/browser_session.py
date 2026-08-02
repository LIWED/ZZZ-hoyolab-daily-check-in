"""Browser-session check-in without reading cookies from Chrome profiles."""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional


EVENT_URL = (
    "https://act.hoyolab.com/bbs/event/signin/zzz/e202406031448091.html"
    "?act_id=e202406031448091&bbs_auth_required=true&bbs_presentation_style=fullscreen"
)
INFO_URL = "https://sg-act-nap-api.hoyolab.com/event/luna/zzz/os/info"
SIGN_URL = "https://sg-act-nap-api.hoyolab.com/event/luna/zzz/os/sign"
ACT_ID = "e202406031448091"


class BrowserSessionError(RuntimeError):
    """Raised when a browser session cannot complete a check-in."""


@dataclass(frozen=True)
class BrowserCheckInResult:
    claimed: bool
    message: str


def profile_path(name: str, root: Path) -> Path:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
        raise ValueError("Account name may contain only letters, numbers, _ and -")
    return root / "browser-sessions" / name


def discover_profiles(root: Path) -> list:
    session_root = root / "browser-sessions"
    if not session_root.is_dir():
        return []
    return sorted(path.name for path in session_root.iterdir() if path.is_dir())


def _check_payload(payload: Any) -> dict:
    if not isinstance(payload, dict):
        raise BrowserSessionError("HoYoLAB returned an invalid response")
    if payload.get("retcode") != 0:
        raise BrowserSessionError(
            "HoYoLAB request failed (retcode={0}): {1}".format(
                payload.get("retcode", "missing"), payload.get("message", "Unknown error")
            )
        )
    return payload


def result_from_payload(info_payload: Any, sign_payload: Optional[Any]) -> BrowserCheckInResult:
    info = _check_payload(info_payload).get("data", {})
    if info.get("is_sign"):
        return BrowserCheckInResult(claimed=False, message="今天已经签到")
    _check_payload(sign_payload)
    return BrowserCheckInResult(claimed=True, message="签到成功")


def _sync_playwright():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise BrowserSessionError(
            "Browser mode is not installed. Run: python -m pip install -e . ; python -m playwright install chromium"
        ) from exc
    return sync_playwright


def setup_browser_session(name: str, root: Path) -> None:
    """Open an isolated Chromium profile and let the user complete login."""
    profile = profile_path(name, root)
    sync_playwright = _sync_playwright()
    try:
        with sync_playwright() as playwright:
            context = playwright.chromium.launch_persistent_context(str(profile), headless=False)
            page = context.pages[0] if context.pages else context.new_page()
            page.goto(EVENT_URL, wait_until="domcontentloaded")
            input("Log in to HoYoLAB in the opened browser, then press Enter here to save this session: ")
            context.close()
    except BrowserSessionError:
        raise
    except Exception as exc:
        raise BrowserSessionError("Could not create the browser session: {0}".format(exc)) from exc


def run_browser_checkin(name: str, root: Path) -> BrowserCheckInResult:
    """Use the named isolated browser session to check in without exposing cookies."""
    profile = profile_path(name, root)
    if not profile.is_dir():
        raise BrowserSessionError("Browser session not found. Run browser-setup first.")
    sync_playwright = _sync_playwright()
    try:
        with sync_playwright() as playwright:
            context = playwright.chromium.launch_persistent_context(str(profile), headless=True)
            page = context.pages[0] if context.pages else context.new_page()
            page.goto(EVENT_URL, wait_until="domcontentloaded")
            payload = page.evaluate(
                """async ({infoUrl, signUrl, actId}) => {
                    const headers = {
                      'accept': 'application/json, text/plain, */*',
                      'content-type': 'application/json;charset=UTF-8',
                      'x-rpc-language': 'zh-cn',
                      'x-rpc-signgame': 'zzz'
                    };
                    const info = await fetch(`${infoUrl}?act_id=${actId}&lang=zh-cn`, {
                      credentials: 'include', headers
                    }).then(response => response.json());
                    if (info.retcode !== 0 || info.data.is_sign) return {info, sign: null};
                    const sign = await fetch(`${signUrl}?act_id=${actId}&lang=zh-cn`, {
                      method: 'POST', credentials: 'include', headers,
                      body: JSON.stringify({act_id: actId, lang: 'zh-cn'})
                    }).then(response => response.json());
                    return {info, sign};
                }""",
                {"infoUrl": INFO_URL, "signUrl": SIGN_URL, "actId": ACT_ID},
            )
            context.close()
    except BrowserSessionError:
        raise
    except Exception as exc:
        raise BrowserSessionError("Browser check-in failed: {0}".format(exc)) from exc
    return result_from_payload(payload.get("info"), payload.get("sign"))
