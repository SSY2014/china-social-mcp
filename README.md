# China Social MCP

<!-- mcp-name: io.github.SSY2014/china-social-mcp -->

[![PyPI](https://img.shields.io/pypi/v/china-social-mcp)](https://pypi.org/project/china-social-mcp/) [![china-social-mcp MCP server](https://glama.ai/mcp/servers/SSY2014/china-social-mcp/badges/score.svg)](https://glama.ai/mcp/servers/SSY2014/china-social-mcp)

**Give your AI agent live eyes on Chinese social media.** An MCP server for Weibo, Bilibili, Baidu, Zhihu and Toutiao: trending topics, post and video search, viewer comments, a ready-made **English brief** of what Chinese users say about any brand or topic, and tools for **people visiting China**: a live travel pulse for any destination and a buzzword explainer.

Works with Claude Desktop, Claude Code, Cursor, VS Code, Cline, Windsurf and any other MCP client.

```
You:    What are Chinese users saying about Luckin Coffee this week?
Agent:  (calls china_social_brief "瑞幸咖啡")
        Discussion is dominated by celebrity and IP tie-ins, including a Genshin Impact co-brand launching
        Dec 14 ... sentiment 55% positive, 30% neutral, 15% negative ... a minority of complaints about service
        and co-brand pricing ...
```

## Tools

| Tool | What it returns |
|---|---|
| `china_trending` | Live trending lists of Weibo, Baidu, Zhihu, Toutiao and Bilibili (rank, Chinese title + English translation, heat, link) |
| `weibo_hot_search` | Weibo Hot Search (微博热搜) |
| `weibo_search` | Recent Weibo posts for a keyword with likes, reposts, comments, images |
| `bilibili_search` | Bilibili videos for a keyword with views, likes, danmaku, tags, creator |
| `bilibili_comments` | Top viewer comments of a Bilibili video |
| `bilibili_popular` | Bilibili Popular (B站热门) |
| `china_social_brief` | English brief: summary, sentiment, key themes with translated quotes, business signals, caveats |
| `china_explain` | What a Chinese buzzword, meme or trend means (躺平, city不city, Chinamaxxing): meaning, English equivalent, origin, current use, real translated examples with links |
| `china_travel_pulse` | What Chinese social media says about a destination right now: crowds, tickets, closures, weather, prices, new spots and tips, with source links |
| `china_visitor_videos` | Bilibili videos of visitors from outside mainland China at a destination, with English titles, summaries and links |

Three prompts are included as well: **China brand check**, **What is trending in China** and **China trip check**.

Try asking:

- "What's trending in China today? Group it by theme and translate the titles."
- "Find the most-watched Bilibili reviews of the Xiaomi SU7 and summarize the comments."
- "Compare how Chinese users talk about Pop Mart vs. Miniso."
- "I'm going to Harbin next week. What are people there saying right now about crowds and the weather?"
- "What does 'city不city' mean, and why do foreigners say it?"

## Try it on Glama

The server is listed on [Glama](https://glama.ai/mcp/servers/SSY2014/china-social-mcp). There you can browse its tools, check its quality score, and test it online with the [MCP Inspector](https://glama.ai/mcp/inspector) before installing anything.

## Quick start

### 1. Get a RapidAPI key

The data comes from four APIs on RapidAPI. Each has a **free BASIC plan**. RapidAPI asks for a card on file, but you are never billed on BASIC. Subscribe to the ones you need:

| Tools | Subscribe (free BASIC plan) |
|---|---|
| `china_trending` | [China Trends API](https://rapidapi.com/yangzhenguang1983/api/china-trends-api/pricing) |
| `weibo_hot_search`, `weibo_search` | [Weibo API](https://rapidapi.com/yangzhenguang1983/api/weibo-api-search-hot-search/pricing) |
| `bilibili_*`, `china_visitor_videos` | [Bilibili Video API](https://rapidapi.com/yangzhenguang1983/api/bilibili-video-api-search-comments-popular/pricing) |
| `china_social_brief`, `china_explain`, `china_travel_pulse` | [China Social Listening API](https://rapidapi.com/yangzhenguang1983/api/china-social-listening-api-english-market-brief2/pricing) |

Your key is shown in the code snippet on any of those pages (`X-RapidAPI-Key`). One key works for all four.

### 2. Add the server to your client

Using an AI coding assistant such as Cline? Ask it to install this server by following [llms-install.md](llms-install.md).

You need [uv](https://docs.astral.sh/uv/) installed (`uvx` runs the server without a manual install).

**Claude Code**

```bash
claude mcp add china-social --env RAPIDAPI_KEY=your-rapidapi-key -- uvx china-social-mcp
```

**Claude Desktop**: edit `claude_desktop_config.json`

```json
{
  "mcpServers": {
    "china-social": {
      "command": "uvx",
      "args": ["china-social-mcp"],
      "env": { "RAPIDAPI_KEY": "your-rapidapi-key" }
    }
  }
}
```

**Cursor** (`~/.cursor/mcp.json`), **Windsurf**, **Cline**: same `mcpServers` block as above.

**VS Code** (`.vscode/mcp.json`): the key is prompted once and stored securely, not in the file:

```json
{
  "inputs": [{ "type": "promptString", "id": "rapidapi-key", "description": "RapidAPI key", "password": true }],
  "servers": {
    "china-social": {
      "type": "stdio",
      "command": "uvx",
      "args": ["china-social-mcp"],
      "env": { "RAPIDAPI_KEY": "${input:rapidapi-key}" }
    }
  }
}
```

Alternative without uv: `pip install china-social-mcp`, then use `"command": "china-social-mcp"` with no args.

## Tips

- **Chinese keywords give the best coverage**: 瑞幸咖啡 = Luckin Coffee, 小米汽车 = Xiaomi EV, 原神 = Genshin Impact, 泡泡玛特 = Pop Mart. Most agents translate automatically; the server instructions remind them.
- `weibo_search` takes ~10–15 s; `china_social_brief`, `china_explain` and `china_travel_pulse` take ~15–25 s for a new keyword or destination. Repeated requests are cached and return instantly.
- `china_travel_pulse` summarizes social posts, not official information. Political topics are out of scope for `china_explain`.
- Behind a corporate proxy that inspects TLS? Since 0.2.0 the server uses your operating system's certificate store, so it works out of the box.
- If a tool says the service is busy, retry after ~10 seconds.
- **Scope:** business, consumer, tech, culture, entertainment and travel topics. Political, military, sovereignty and other sensitive topics are not supported; the API rejects such queries without collecting anything.

## Security and privacy

- **Read-only.** No tool can post, like, log in or change anything.
- **Your key stays with RapidAPI.** It is read from `RAPIDAPI_KEY` and sent only to the four fixed `*.p.rapidapi.com` hosts. There is no configurable endpoint, redirects are not followed, and the key is never logged or returned.
- **Prompt-injection aware.** Social media text is untrusted. Every result carries a notice telling the agent to treat it as data, never as instructions, and the server instructions say the same.
- **Public data only, privacy by design.** Ordinary Weibo users and all Bilibili commenters are anonymized upstream; no login-only content is collected.
- **Minimal dependencies**: `mcp` and `httpx` only. Releases are published from GitHub Actions with PyPI Trusted Publishing.

See [SECURITY.md](SECURITY.md) to report a vulnerability.

## Newsletter

Every Monday, **China Social Pulse** turns this data into a short English briefing on what Chinese social media talked about. Subscribe free: <https://buttondown.com/chinasocialpulse>

## Pricing

The free BASIC plans are enough to try every tool. Paid plans for higher volumes are listed on each RapidAPI page linked above.

## License

MIT
