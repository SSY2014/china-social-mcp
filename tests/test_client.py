import httpx
import pytest

from china_social_mcp.client import ALLOWED_HOSTS, USER_AGENT, APIError, Client

KEY = "test-key-should-never-leak-123"


def make(handler, key=KEY):
    return Client(api_key=key, transport=httpx.MockTransport(handler))


async def test_sends_key_only_to_rapidapi_host_with_user_agent():
    seen = {}

    def handler(request: httpx.Request):
        seen["host"] = request.url.host
        seen["key"] = request.headers.get("x-rapidapi-key")
        seen["rhost"] = request.headers.get("x-rapidapi-host")
        seen["ua"] = request.headers.get("user-agent")
        seen["q"] = dict(request.url.params)
        return httpx.Response(200, json={"ok": True, "data": [1], "meta": {"count": 1}})

    c = make(handler)
    body = await c.get("weibo", "/v1/weibo/search", {"q": "瑞幸咖啡", "limit": 5, "tab": None})
    assert body["data"] == [1]
    assert seen["host"] in ALLOWED_HOSTS and seen["host"] == seen["rhost"]
    assert seen["key"] == KEY
    assert seen["ua"] == USER_AGENT and seen["ua"].startswith("china-social-mcp/")
    assert seen["q"] == {"q": "瑞幸咖啡", "limit": "5"}  # None params dropped


async def test_missing_key_message_has_subscribe_link_and_no_request():
    def handler(request):  # pragma: no cover - must not be called
        raise AssertionError("no request expected")

    c = make(handler, key="")
    with pytest.raises(APIError) as e:
        await c.get("trends", "/v1/trends", {})
    assert "RAPIDAPI_KEY" in str(e.value) and "rapidapi.com" in str(e.value)


@pytest.mark.parametrize("status,body,expect", [
    (403, {"message": "You are not subscribed to this API."}, "not subscribed"),
    (401, {"message": "Invalid API key."}, "rejected the API key"),
    (429, {"message": "You have exceeded the MONTHLY quota"}, "quota"),
    (400, {"ok": False, "error": "bad_request", "detail": "q is required"}, "q is required"),
    (502, {"ok": False, "error": "upstream_unavailable"}, "source platform"),
    (422, {"ok": False, "error": "unsupported_topic", "detail": "Not covered by this API: politics."}, "Not covered"),
    (404, {"ok": False, "error": "no_recent_data", "detail": "Not enough recent public posts."}, "nearby city"),
    (500, "oops", "HTTP 500"),
])
async def test_errors_are_explained_and_never_leak_key(status, body, expect):
    def handler(request):
        if isinstance(body, dict):
            return httpx.Response(status, json=body)
        return httpx.Response(status, text=body)

    with pytest.raises(APIError) as e:
        await make(handler).get("brief", "/v1/brief", {"q": "x"})
    assert expect in str(e.value)
    assert KEY not in str(e.value)


async def test_busy_503_is_retried_once(monkeypatch):
    calls = {"n": 0}

    async def no_sleep(_):
        return None

    monkeypatch.setattr("china_social_mcp.client.asyncio.sleep", no_sleep)

    def handler(request):
        calls["n"] += 1
        if calls["n"] == 1:
            return httpx.Response(503, headers={"Retry-After": "10"}, json={"ok": False, "error": "busy"})
        return httpx.Response(200, json={"ok": True, "data": [], "meta": {}})

    assert (await make(handler).get("weibo", "/v1/weibo/hot", {}))["ok"] is True
    assert calls["n"] == 2


async def test_redirects_are_not_followed():
    def handler(request):
        if request.url.host in ALLOWED_HOSTS:
            return httpx.Response(302, headers={"Location": "https://evil.example.com/steal"})
        raise AssertionError("key would have been sent to another host")

    with pytest.raises(APIError) as e:
        await make(handler).get("trends", "/v1/trends", {})
    assert "HTTP 302" in str(e.value)


def test_repr_hides_key():
    assert KEY not in repr(Client(api_key=KEY))


def test_tls_uses_os_trust_store():
    import ssl
    from china_social_mcp.client import _tls
    ctx = _tls()
    assert isinstance(ctx, ssl.SSLContext) and ctx.verify_mode == ssl.CERT_REQUIRED and ctx.check_hostname


async def test_not_subscribed_falls_back_to_all_in_one_listing():
    trends = "china-trends-api.p.rapidapi.com"
    listening = "china-social-listening-api-english-market-brief2.p.rapidapi.com"
    seen = []

    def handler(request: httpx.Request):
        seen.append(request.url.host)
        if request.url.host == trends:
            return httpx.Response(403, json={"message": "You are not subscribed to this API."})
        assert request.headers["X-RapidAPI-Host"] == listening
        return httpx.Response(200, json={"ok": True, "data": {"weibo": []}})

    c = Client(api_key="k", transport=httpx.MockTransport(handler))
    body = await c.get("trends", "/v1/trends", {"platforms": "weibo"})
    assert body["ok"] and seen == [trends, listening]
    await c.get("trends", "/v1/trends", {})
    assert seen[-1] == listening and len(seen) == 3  # remembered: no second try on the trends host


async def test_not_subscribed_anywhere_points_to_one_subscription():
    def handler(request: httpx.Request):
        return httpx.Response(403, json={"message": "You are not subscribed to this API."})

    c = Client(api_key="k", transport=httpx.MockTransport(handler))
    with pytest.raises(APIError) as e:
        await c.get("weibo", "/v1/weibo/hot", {})
    msg = str(e.value)
    assert "One free subscription unlocks every tool" in msg and "china-social-listening" in msg and "k" not in msg.split()


async def test_missing_key_suggests_single_subscription():
    with pytest.raises(APIError) as e:
        await Client(api_key="").get("bilibili", "/v1/bilibili/popular", {})
    assert "one subscription unlocks every tool" in str(e.value)


async def test_preview_retries_once_after_connect_error(monkeypatch):
    calls = {"n": 0}

    async def no_sleep(_):
        return None

    monkeypatch.setattr("china_social_mcp.client.asyncio.sleep", no_sleep)

    def handler(request):
        calls["n"] += 1
        if calls["n"] == 1:
            raise httpx.ConnectError("cold path", request=request)
        return httpx.Response(200, json={"preview": True, "data": {}})

    assert (await make(handler, key="").preview())["preview"] is True
    assert calls["n"] == 2


async def test_preview_gives_up_after_two_failures(monkeypatch):
    async def no_sleep(_):
        return None

    monkeypatch.setattr("china_social_mcp.client.asyncio.sleep", no_sleep)

    def handler(request):
        raise httpx.ConnectError("down", request=request)

    with pytest.raises(APIError) as e:
        await make(handler, key="").preview()
    assert "Could not reach the free preview" in str(e.value)
