# Proposal

Linear issue: **BOT-2** — Safe fetcher with SSRF guard.

## Why

BotCheck fetches URLs that strangers type into a form. Without a guard, anyone could point it at `localhost`, a home network address or a cloud metadata endpoint and read what comes back (SSRF). Every scanner check (robots, headers, bot signals, challenge detection) needs to fetch pages, so they all depend on one safe fetcher. It must exist before any of them.

## What Changes

- Add a safe fetcher module that takes one user-supplied URL and returns the response status, headers, final URL and a capped body.
- Accept only `http` and `https` URLs on ports 80 and 443. Reject userinfo (`user@host`), empty hosts and over-long URLs.
- Resolve the hostname and reject it if **any** resolved address is private, loopback, link-local, cloud metadata, unspecified, multicast or reserved (IPv4 and IPv6, including IPv4-mapped IPv6 and odd IP spellings).
- Connect to the address that was checked, so a hostname cannot change its answer between the check and the connection (DNS rebinding).
- Follow redirects manually: at most 5, and the full guard runs again on every redirect target.
- Enforce a 10 s total timeout and a 2 MB body cap (measured after decompression). A larger body is cut off and flagged, not an error.
- Send `User-Agent: BotCheck/0.1 (+https://github.com/ralphp1121/botchecker-linear)` on every request.
- Return plain-English errors for blocked or failed fetches. Errors never expose resolved internal IPs.
- Never retry. A failed or blocked fetch is reported once.
- Add `httpx` as a runtime dependency (it is currently dev-only).

## Capabilities

### New Capabilities
- `safe-fetch`: fetching a user-supplied URL safely: URL validation, address blocking after DNS and after every redirect, redirect, time and size limits, honest User-Agent and safe error reporting.

### Modified Capabilities
<!-- none -->

## Impact

- New files: `src/botcheck/fetcher.py` (and an address-guard helper if it reads better split out), `tests/test_fetcher.py`.
- Edited files: `pyproject.toml` (move `httpx` to runtime dependencies), `README.md` (short note on what the fetcher refuses).
- No new HTTP endpoint. Nothing in the web app calls the fetcher yet, so BOT-2 adds no new public attack surface by itself.
- Unblocks BOT-3 (robots.txt), BOT-4 (security headers), BOT-5 (bot signals) and BOT-6 (challenge detection).
- Needs the secops threat model (gate 1) before Ralph approves the spec.

## Out of Scope

- The per-scan budget of about 5 outbound requests. The scanner that combines the checks owns it. The fetcher only caps redirects.
- Parsing robots.txt, headers or signatures (BOT-3 to BOT-5).
- Detecting challenge, block or rate-limit pages (BOT-6). The fetcher returns the response as it is and never tries to get around one.
- Per-IP rate limiting, result caching and trusting `X-Forwarded-*` headers (BOT-9).
- Any web route or UI that accepts a URL (BOT-8).
- Proxy support, cookies, authentication and custom headers from the user.
