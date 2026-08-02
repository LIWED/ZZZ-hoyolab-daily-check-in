from pathlib import Path

import pytest

from zzz_checkin.browser_session import EVENT_URL, BrowserSessionError, discover_profiles, profile_path, result_from_payload


def test_profile_path_is_isolated_from_normal_chrome_data(tmp_path: Path) -> None:
    """Using Chrome's default profile would expose unrelated browser sessions."""
    assert profile_path("account-one", tmp_path) == tmp_path / "browser-sessions" / "account-one"


def test_event_url_contains_the_required_activity_id() -> None:
    """Omitting act_id makes the HoYoLAB event page report an invalid parameter."""
    assert "act_id=e202406031448091" in EVENT_URL


def test_profile_path_rejects_unsafe_name(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        profile_path("../Chrome", tmp_path)


def test_discover_profiles_returns_each_isolated_session(tmp_path: Path) -> None:
    profile_path("one", tmp_path).mkdir(parents=True)
    profile_path("two", tmp_path).mkdir(parents=True)

    assert discover_profiles(tmp_path) == ["one", "two"]


def test_result_reports_already_signed_without_post() -> None:
    """Ignoring is_sign would issue an unnecessary check-in request."""
    result = result_from_payload({"retcode": 0, "data": {"is_sign": True}}, None)

    assert result.claimed is False
    assert result.message == "今天已经签到"


def test_result_exposes_server_retcode_without_cookie() -> None:
    with pytest.raises(BrowserSessionError, match="retcode=-500001"):
        result_from_payload({"retcode": -500001, "message": "网络出小差了"}, None)
