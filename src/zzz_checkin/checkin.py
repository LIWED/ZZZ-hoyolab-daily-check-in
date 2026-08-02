"""Minimal client for the HoYoLAB ZZZ daily check-in event."""

from dataclasses import dataclass
import os
from typing import Any, Callable

import requests


ACT_ID = "e202406031448091"
INFO_URL = "https://sg-act-nap-api.hoyolab.com/event/luna/zzz/os/info"
SIGN_URL = "https://sg-act-nap-api.hoyolab.com/event/luna/zzz/os/sign"
DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36"
)


class CheckInError(RuntimeError):
    """Raised when HoYoLAB rejects or cannot complete a check-in."""


@dataclass(frozen=True)
class CheckInResult:
    claimed: bool
    message: str


def _headers(cookie: str) -> dict:
    return {
        "Cookie": cookie,
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Content-Type": "application/json;charset=UTF-8",
        "Origin": "https://act.hoyolab.com",
        "Referer": "https://act.hoyolab.com/",
        "User-Agent": os.environ.get("ZZZ_USER_AGENT", DEFAULT_USER_AGENT),
        "x-rpc-language": "zh-cn",
        "x-rpc-signgame": "zzz",
    }


def _json(response: Any) -> dict:
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, dict) or payload.get("retcode") != 0:
        if isinstance(payload, dict):
            message = payload.get("message", "Unknown HoYoLAB error")
            retcode = payload.get("retcode", "missing")
            raise CheckInError("HoYoLAB request failed (retcode={0}): {1}".format(retcode, message))
        raise CheckInError("HoYoLAB request failed: Invalid response")
    return payload


def check_in(cookie: str, request: Callable[..., Any] = requests.request) -> CheckInResult:
    """Claim today's ZZZ reward or report that it was already claimed."""
    if not cookie.strip():
        raise CheckInError("Cookie is empty")

    options = {
        "headers": _headers(cookie),
        "params": {"act_id": ACT_ID, "lang": "zh-cn"},
        "timeout": 20,
        "allow_redirects": False,
    }
    try:
        info = _json(request("GET", INFO_URL, **options)).get("data", {})
        if info.get("is_sign"):
            return CheckInResult(claimed=False, message="今天已经签到")
        sign_options = dict(options)
        sign_options["json"] = {"act_id": ACT_ID, "lang": "zh-cn"}
        _json(request("POST", SIGN_URL, **sign_options))
    except requests.RequestException as exc:
        raise CheckInError("无法连接 HoYoLAB，请稍后重试。") from exc
    return CheckInResult(claimed=True, message="签到成功")
