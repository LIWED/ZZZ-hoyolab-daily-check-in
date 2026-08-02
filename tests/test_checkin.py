from zzz_checkin.checkin import CheckInError, check_in


class Response:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self.payload


def test_claims_today_reward_when_not_signed() -> None:
    """Changing the sign POST to a GET would leave today's reward unclaimed."""
    calls = []

    def request(method, url, **kwargs):
        calls.append((method, url, kwargs))
        if url.endswith("/info"):
            return Response({"retcode": 0, "data": {"is_sign": False, "total_sign_day": 2}})
        if url.endswith("/sign"):
            return Response({"retcode": 0, "message": "OK"})
        raise AssertionError(url)

    result = check_in("ltoken=secret", request=request)

    assert result.claimed is True
    assert result.message == "签到成功"
    assert [call[0] for call in calls] == ["GET", "POST"]
    assert all(call[2]["allow_redirects"] is False for call in calls)
    assert calls[0][2]["headers"]["User-Agent"].startswith("Mozilla/5.0")
    assert calls[0][2]["headers"]["x-rpc-signgame"] == "zzz"
    assert calls[1][2]["json"] == {"act_id": "e202406031448091", "lang": "zh-cn"}


def test_reports_already_claimed_without_sign_request() -> None:
    """Ignoring is_sign would submit unnecessary duplicate check-ins."""
    def request(method, url, **kwargs):
        assert method == "GET"
        return Response({"retcode": 0, "data": {"is_sign": True, "total_sign_day": 2}})

    result = check_in("ltoken=secret", request=request)

    assert result.claimed is False
    assert result.message == "今天已经签到"


def test_api_error_raises_without_echoing_cookie() -> None:
    """Removing API validation could incorrectly report a failed sign-in as success."""
    def request(method, url, **kwargs):
        return Response({"retcode": -100, "message": "Invalid cookie"})

    try:
        check_in("ltoken=secret", request=request)
    except CheckInError as exc:
        assert "ltoken=secret" not in str(exc)
        assert "retcode=-100" in str(exc)
    else:
        raise AssertionError("Expected CheckInError")
