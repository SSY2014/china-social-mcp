import httpx
import pytest

from china_social_mcp import server
from china_social_mcp.client import Client

TOOLS = {"china_trending", "weibo_hot_search", "weibo_search", "bilibili_search", "bilibili_comments",
         "bilibili_popular", "china_social_brief"}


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
    assert {"china_brand_check", "china_trends_today"} <= names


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
