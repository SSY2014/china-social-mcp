# Security policy

## Reporting a vulnerability

Please report vulnerabilities privately via **GitHub → Security → Report a vulnerability** on this repository (private vulnerability reporting). Do not open a public issue. We aim to respond within 3 business days.

## Design guarantees

- The server is **read-only**: it only performs HTTP GET requests to the four fixed RapidAPI hosts listed in `src/china_social_mcp/client.py`.
- The RapidAPI key is read from the `RAPIDAPI_KEY` environment variable only. It is never written to disk, logged, included in error messages or returned in tool results.
- There is no configurable base URL and HTTP redirects are not followed, so the key cannot be redirected to another host.
- Inputs are validated: keyword length ≤ 100 characters with control characters stripped, numeric ranges enforced, and Bilibili video references reduced to a BV id before they are sent.
- Tool results contain user-generated social media text. Every result carries a notice that this text is untrusted data. MCP clients should still apply their own prompt-injection safeguards.
- Runtime dependencies are limited to `mcp` and `httpx`.
- Releases are built and uploaded by GitHub Actions using PyPI Trusted Publishing (OIDC); no long-lived PyPI token exists.
