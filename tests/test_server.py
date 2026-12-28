import httpx
import pytest

from china_social_mcp import server
from china_social_mcp.client import Client

TOOLS = {"china_trending", "weibo_hot_search", "weibo_search", "bilibili_search", "bilibili_comments",
         "bilibili_popular", "china_social_brief", "china_explain", "china_travel_pulse", "china_visitor_videos"}


@pytest.fixture
def captured(monkeypatch):
    seen = []

    def handler(request: httpx.Request):
        seen.append(request)
        return httpx.Response(200, json={"ok": True, "data": {"echo": request.url.path}, "meta": {"count": 0}})

    monkeypatch.setattr(server, "client", Client(api_key="k", transport=httpx.MockTransport(handler)))
    return seen


async def test_lists_all_tools_read_only():
    tools = {t.name: t for t in await server.mcp.list_tools()}
    assert set(tools) == TOOLS
    for t in tools.values():
        assert t.annotations and t.annotations.read_only_hint is True and t.annotations.destructive_hint is False
        assert t.description and len(t.description) > 40


async def test_prompts_registered():
    names = {p.name for p in await server.mcp.list_prompts()}
    assert {"china_brand_check", "china_outbound_view", "china_trends_today", "china_trip_check"} <= names


async def test_trending_joins_platforms_and_adds_notice(captured):
    res = await server.china_trending(platforms=["weibo", "zhihu", "weibo"], limit=5)
    assert res["notice"].startswith("Text fields are user-generated")
    req = captured[-1]
    assert req.url.host == "china-trends-api.p.rapidapi.com"
    assert req.url.params["platforms"] == "weibo,zhihu" and req.url.params["limit"] == "5"


async def test_comments_extracts_bvid_from_url(captured):
    await server.bilibili_comments(video="https://www.bilibili.com/video/BV1kgkiz8Ezz/?spm=abc&evil=1", limit=3)
    assert captured[-1].url.params["video"] == "BV1kgkiz8Ezz"


async def test_comments_rejects_non_bvid(captured):
    with pytest.raises(Exception) as e:
        await server.bilibili_comments(video="https://example.com/not-a-video", limit=3)
    assert "BV id" in str(e.value)
    assert not captured


async def test_keyword_control_chars_stripped(captured):
    await server.weibo_search(query="瑞幸\x00咖啡\n", limit=3)
    assert captured[-1].url.params["q"] == "瑞幸 咖啡"


async def test_call_tool_through_mcp_layer_validates_ranges(captured):
    with pytest.raises(Exception):
        await server.mcp.call_tool("weibo_hot_search", {"limit": 500})
    out = await server.mcp.call_tool("weibo_hot_search", {"limit": 10})
    assert out is not None and captured[-1].url.params["limit"] == "10"


async def test_visitor_tools_route_to_listing_hosts(captured):
    await server.china_explain(term="city不city")
    assert captured[-1].url.host == "china-social-listening-api-english-market-brief2.p.rapidapi.com"
    assert captured[-1].url.path == "/v1/explain" and captured[-1].url.params["term"] == "city不city"
    await server.china_travel_pulse(destination="Harbin")
    assert captured[-1].url.path == "/v1/travel/pulse" and captured[-1].url.params["destination"] == "Harbin"
    await server.china_visitor_videos(destination="张家界", limit=5)
    assert captured[-1].url.host == "bilibili-video-api-search-comments-popular.p.rapidapi.com"
    assert captured[-1].url.path == "/v1/travel/videos" and captured[-1].url.params["limit"] == "5"



async def test_trending_without_key_uses_public_preview(monkeypatch):
    seen = []

    def handler(request: httpx.Request):
        seen.append(request)
        return httpx.Response(200, json={"preview": True, "fetched_at": "t", "notice": "Free preview.",
                                         "subscribe": "https://rapidapi.com/x",
                                         "data": {"weibo": [{"rank": i} for i in range(5)], "baidu": [{"rank": 1}]}})
    monkeypatch.setattr(server, "client", Client(api_key="", transport=httpx.MockTransport(handler)))
    res = await server.china_trending(platforms=["weibo"], limit=3)
    assert res["preview"] and len(res["data"]["weibo"]) == 3 and list(res["data"]) == ["weibo"]
    req = seen[-1]
    assert req.url.path == "/preview/trends" and "x-rapidapi-key" not in {k.lower() for k in req.headers}
    assert res["newsletter"].endswith("https://buttondown.com/chinasocialpulse")


async def test_trending_accepts_douyin(captured):
    await server.china_trending(platforms=["douyin", "weibo"], limit=3)
    assert captured[-1].url.params["platforms"] == "douyin,weibo"


async def test_other_tools_without_key_still_ask_for_key(monkeypatch):
    from mcp.server.mcpserver.exceptions import ToolError
    monkeypatch.setattr(server, "client", Client(api_key=""))
    with pytest.raises(ToolError) as e:
        await server.china_explain(term="city不city")
    assert "one subscription unlocks every tool" in str(e.value)
