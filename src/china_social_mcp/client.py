"""Small, defensive HTTP client for the China Social APIs on RapidAPI.

Security properties (see SECURITY.md):
* The RapidAPI key comes only from the ``RAPIDAPI_KEY`` environment variable.
* It is sent only to the fixed RapidAPI hosts in ``PRODUCTS``. There is deliberately no
  configurable base URL, so a malicious config or prompt cannot redirect the key elsewhere.
* Redirects are not followed, so the key header can never be forwarded to another host.
* The key never appears in logs, exceptions or tool results.
"""
from __future__ import annotations

import asyncio
import os
import ssl
from typing import Any

import httpx

from . import __version__

PROVIDER_URL = "https://rapidapi.com/yangzhenguang1983/api/"

PRODUCTS: dict[str, dict[str, str]] = {
    "trends": {"host": "china-trends-api.p.rapidapi.com", "slug": "china-trends-api",
               "name": "China Trends API"},
    "weibo": {"host": "weibo-api-search-hot-search.p.rapidapi.com", "slug": "weibo-api-search-hot-search",
              "name": "Weibo API"},
    "bilibili": {"host": "bilibili-video-api-search-comments-popular.p.rapidapi.com",
                 "slug": "bilibili-video-api-search-comments-popular", "name": "Bilibili Video API"},
    "brief": {"host": "china-social-listening-api-english-market-brief2.p.rapidapi.com",
              "slug": "china-social-listening-api-english-market-brief2", "name": "China Social Listening API"},
}
ALLOWED_HOSTS = frozenset(p["host"] for p in PRODUCTS.values())

USER_AGENT = f"china-social-mcp/{__version__} (+https://pypi.org/project/china-social-mcp/)"


def _tls() -> ssl.SSLContext | bool:
    """Verify TLS against the operating system's trust store, so corporate TLS-inspection CAs work out of the box."""
    try:
        import truststore
        return truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    except Exception:  # noqa: BLE001  (truststore unavailable: fall back to certifi via httpx defaults)
        return True


def subscribe_url(product: str) -> str:
    return PROVIDER_URL + PRODUCTS[product]["slug"] + "/pricing"


class APIError(Exception):
    """An error whose message is safe to show to the user or the agent (never contains the key)."""


def _retry_after(r: httpx.Response) -> float:
    try:
        return float(min(15, max(1, int(r.headers.get("retry-after", "10")))))
    except ValueError:
        return 10.0


def _explain(r: httpx.Response, product: str) -> str:
    name, url = PRODUCTS[product]["name"], subscribe_url(product)
    try:
        body = r.json()
    except ValueError:
        body = {}
    if not isinstance(body, dict):
        body = {}
    msg = str(body.get("message") or body.get("detail") or body.get("error") or "")[:200]
    low, s = msg.lower(), r.status_code
    if s in (401, 403):
        if "not subscribed" in low:
            return (f"Your RapidAPI key is not subscribed to {name}. Subscribe to a plan (BASIC is free) at {url} "
                    "and retry.")
        if s == 401 or "invalid api key" in low or ("key" in low and "invalid" in low):
            return "RapidAPI rejected the API key. Check the RAPIDAPI_KEY environment variable."
        return f"Access to {name} was denied (HTTP {s}). Make sure your RapidAPI key is subscribed: {url}"
    if s == 429:
        return f"The quota or rate limit of your {name} plan is reached. Wait, or upgrade at {url}."
    if s == 400:
        return f"Invalid parameters: {msg or 'bad request'}."
    if s == 422:
        return f"{msg or 'This topic is not covered by the API.'}"
    if s == 404:
        return (f"{msg or 'No recent public data was found.'} Try a nearby city, a better-known attraction, "
                "or the Chinese name.")
    if s == 503:
        return f"{name} is busy right now. Retry in about 10 seconds."
    if s in (502, 504):
        return (f"{name}: the source platform did not respond as expected, or not enough public data was found. "
                "Retry later or try a different (Chinese) keyword.")
    return f"{name} returned HTTP {s}. Please retry later."


class Client:
    def __init__(self, api_key: str | None = None, transport: httpx.AsyncBaseTransport | None = None) -> None:
        self._key = (api_key if api_key is not None else os.environ.get("RAPIDAPI_KEY", "")).strip()
        self._transport = transport
        self._http: httpx.AsyncClient | None = None

    def __repr__(self) -> str:  # never leak the key through repr()
        return f"Client(key={'set' if self._key else 'missing'})"

    def _client(self) -> httpx.AsyncClient:
        if self._http is None:
            self._http = httpx.AsyncClient(transport=self._transport, follow_redirects=False, verify=_tls(),
                                           headers={"User-Agent": USER_AGENT})
        return self._http

    async def aclose(self) -> None:
        if self._http is not None:
            await self._http.aclose()
            self._http = None

    async def get(self, product: str, path: str, params: dict[str, Any], timeout: float = 60) -> dict[str, Any]:
        p = PRODUCTS[product]
        if not self._key:
            raise APIError("RAPIDAPI_KEY is not set. Create a free RapidAPI account, subscribe to the API you need "
                           f"(BASIC plans are free), e.g. {subscribe_url(product)}, and put your key in the "
                           "RAPIDAPI_KEY environment variable of this MCP server.")
        host = p["host"]
        assert host in ALLOWED_HOSTS and path.startswith("/v1/")
        url = f"https://{host}{path}"
        headers = {"X-RapidAPI-Key": self._key, "X-RapidAPI-Host": host}
        query = {k: v for k, v in params.items() if v is not None}
        r: httpx.Response | None = None
        for attempt in range(2):
            try:
                r = await self._client().get(url, params=query, headers=headers, timeout=timeout)
            except httpx.TimeoutException:
                raise APIError(f"{p['name']} did not answer within {timeout:.0f} s. Please retry.") from None
            except httpx.HTTPError as e:
                raise APIError(f"Could not reach RapidAPI ({type(e).__name__}). Check the network and retry.") from None
            if r.status_code == 503 and attempt == 0:
                await asyncio.sleep(_retry_after(r))
                continue
            break
        assert r is not None
        if r.status_code != 200:
            raise APIError(_explain(r, product))
        try:
            body = r.json()
        except ValueError:
            raise APIError(f"{p['name']} returned an invalid response. Please retry.") from None
        if not isinstance(body, dict):
            raise APIError(f"{p['name']} returned an unexpected response. Please retry.")
        return body
