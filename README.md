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
| `china_trending` | Live trending lists of Douyin, Weibo, Baidu, Zhihu, Toutiao and Bilibili (rank, Chinese title + English translation, heat, link) |
| `weibo_hot_search` | Weibo Hot Search (微博热搜) |
| `weibo_search` | Recent Weibo posts for a keyword with likes, reposts, comments, images |
| `bilibili_search` | Bilibili videos for a keyword with views, likes, danmaku, tags, creator |
| `bilibili_comments` | Top viewer comments of a Bilibili video |
| `bilibili_popular` | Bilibili Popular (B站热门) |
| `china_social_brief` | English brief: summary, sentiment, key themes with translated quotes, business signals, caveats |
| `china_explain` | What a Chinese buzzword, meme or trend means (躺平, city不city, Chinamaxxing): meaning, English equivalent, origin, current use, real translated examples with links |
| `china_travel_pulse` | What Chinese social media says about a destination right now: crowds, tickets, closures, weather, prices, new spots and tips, with source links |
| `china_visitor_videos` | Bilibili videos of visitors from outside mainland China at a destination, with English titles, summaries and links |

Four prompts are included as well: **China brand check**, **How Chinese travelers see it** (how Chinese visitors and shoppers talk about a destination or brand abroad, e.g. a European city or wine region), **What is trending in China** and **China trip check**.

Try asking:

- "What's trending in China today? Group it by theme and translate the titles."
- "Find the most-watched Bilibili reviews of the Xiaomi SU7 and summarize the comments."
- "Compare how Chinese users talk about Pop Mart vs. Miniso."
- "I'm going to Harbin next week. What are people there saying right now about crowds and the weather?"
- "What does 'city不city' mean, and why do foreigners say it?"

## Example outputs

Real answers, trimmed (December 2026).

**`china_travel_pulse` – "Harbin"**
```json
{"destination": "Harbin", "destination_zh": "哈尔滨",
 "pulse": {"overview": "Harbin is in full winter-season mode: the 28th Ice and Snow World is being built and Yabuli's slopes are open.",
           "signals": [{"category": "weather_season", "severity": "warning",
                        "detail": "Posts report temperatures around minus 21°C; dress for severe cold.",
                        "sources": [{"source": "weibo", "url": "https://m.weibo.cn/detail/…"}]},
                       {"category": "crowds", "severity": "info",
                        "detail": "Volga Manor is recommended as a less crowded, family-friendly alternative."}]},
 "disclaimer": "Summarized from public Chinese social-media posts; not official information."}
```

**`china_explain` – "city不city"**
```json
{"term": "city不city",
 "explanation": {"pinyin": "city bù city", "type": "meme",
                 "meaning": "A playful bilingual catchphrase asking whether something feels urban, stylish or cosmopolitan.",
                 "english_equivalent": "Is it city or not? / How very city is that?",
                 "origin": "Spread around mid-2024 through foreign vloggers' videos in China; the first creator is unclear."},
 "examples": [{"source": "weibo", "text_en": "Some winter atmosphere: Chaoyang is still too city.", "url": "https://m.weibo.cn/detail/…"}]}
```

**`china_trending` – Weibo**
```json
{"weibo": [{"rank": 1, "title": "坐飞机带充电宝要求再升级", "title_en": "Rules for bringing power banks on planes upgraded again", "hot_value": 1180425},
           {"rank": 2, "title": "王楚钦孙颖莎WTT总决赛混双夺冠", "title_en": "Wang Chuqin and Sun Yingsha win mixed doubles title at WTT Finals", "hot_value": 884663}]}
```

## Try it on Glama

The server is listed on [Glama](https://glama.ai/mcp/servers/SSY2014/china-social-mcp). There you can browse its tools, check its quality score, and test it online with the [MCP Inspector](https://glama.ai/mcp/inspector) before installing anything.

## Quick start

**No key yet?** The server starts without one: `china_trending` then returns a free preview (top 5 non-political trending topics per platform, with English titles), so you can try it right away. All other tools need a key.

### 1. Get a free RapidAPI key (about 2 minutes)

1. Create a free account at [rapidapi.com](https://rapidapi.com).
2. Subscribe to the **free BASIC plan of the [China Social Listening API](https://rapidapi.com/yangzhenguang1983/api/china-social-listening-api-english-market-brief2/pricing)**. **This one subscription unlocks every tool** of this server (20 free calls per month, hard limit). RapidAPI asks for a card on file, but BASIC plans are never billed.
3. Copy your key from the code snippet on that page (`X-RapidAPI-Key`).

Need more volume for one kind of data? Each data source also has its own API with a bigger free plan: [China Trends](https://rapidapi.com/yangzhenguang1983/api/china-trends-api/pricing) (100 calls/month), [Weibo](https://rapidapi.com/yangzhenguang1983/api/weibo-api-search-hot-search/pricing), [Bilibili](https://rapidapi.com/yangzhenguang1983/api/bilibili-video-api-search-comments-popular/pricing). The server uses whichever of your subscriptions covers a tool. One key works for all of them.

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

## No-code and batch runs: Apify Store

Need the raw trending lists on a schedule, without an MCP client? **[China Hot Trends on Apify Store](https://apify.com/StevenYang2014/china-hot-trends)** returns Douyin, Weibo, Baidu, Zhihu, Toutiao and Bilibili hot lists as one dataset (JSON/CSV/Excel), at $1 per 1,000 items. **[Weibo Search](https://apify.com/StevenYang2014/weibo-search)** returns public posts by keyword ($8 per 1,000 posts, no login, ordinary users anonymized). You can schedule both, or call them from Make, Zapier, n8n or the Apify MCP server.

## Pricing

The free BASIC plans are enough to try every tool. Paid plans for higher volumes are listed on each RapidAPI page linked above.

## License

MIT
