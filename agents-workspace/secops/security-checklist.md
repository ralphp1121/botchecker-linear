# BotCheck security checklist

Derived from the hard rules in `CLAUDE.md` and `openspec/config.yaml`. Use it for threat models (gate 1) and reviews (gate 2). Add new items when you learn a BotCheck-specific risk.

## Outbound requests (scanner)
- [ ] Only `http` and `https`. Reject other schemes, userinfo (`user@host`) and odd ports if the spec forbids them.
- [ ] Hostname resolved, then **every resolved address** checked. Blocked: private (RFC 1918), loopback, link-local, cloud metadata (169.254.169.254), unspecified, multicast, IPv6 equivalents (`::1`, `fc00::/7`, `fe80::/10`, IPv4-mapped).
- [ ] Odd IP forms handled: decimal, octal, hex, short forms.
- [ ] **Guard re-applied after every redirect**, not just the first URL.
- [ ] DNS rebinding: connect to the checked IP, or re-check at connect time.
- [ ] At most about 5 outbound requests per scan; max 5 redirects; 10 s timeout; 2 MB body cap; no retry loops.
- [ ] Honest User-Agent (`BotCheck/0.1 (+repo URL)`).
- [ ] Never bypass a challenge, CAPTCHA, block or rate limit: detect, report, stop.
- [ ] Decompression and parse limits (no zip bombs, huge headers, huge robots.txt).

## Untrusted input and output
- [ ] User URL validated and length-limited.
- [ ] Anything from the scanned site (headers, cookies, robots.txt text, script hosts) treated as hostile. Jinja2 autoescape on. No `|safe` on scanned data.
- [ ] JSON export contains no internal data (resolved internal IPs, stack traces).
- [ ] HTMX endpoints: method restrictions, CSRF considered where state changes, no open redirects.
- [ ] Error messages are plain English and leak no internals.

## Data and logging
- [ ] No personal data in logs: no client IPs, no full URLs with query strings, no cookies or tokens.
- [ ] Rate-limit and cache keys do not store raw IPs or full URLs longer than needed (hash or truncate).
- [ ] Result cache is short-lived and cannot serve one user's scan to another in a harmful way.

## Signatures (`signatures.json`)
- [ ] Every rule has `vendor`, `type`, `match`, `source_url`. Test enforces it.
- [ ] Sources are public. No proprietary or employer knowledge.
- [ ] Regexes safe from catastrophic backtracking (ReDoS).

## Abuse protection (BotCheck itself)
- [ ] Per-IP rate limit works behind a proxy (trusted `X-Forwarded-For` handling, not spoofable).
- [ ] Cannot be used to scan internal networks, or as a traffic amplifier or proxy.
- [ ] Concurrency cap so one user cannot exhaust the free tier.

## Supply chain and CI
- [ ] Dependencies pinned; new dependencies justified; no known high or critical CVEs (`pip-audit` if available).
- [ ] GitHub Actions: minimal `permissions:`, pinned action versions, no secrets exposed to forked PRs.
- [ ] No secrets in repo, logs, test fixtures or Linear comments. `.env` stays ignored.

## Hosting and headers (when deployed)
- [ ] BotCheck sets the headers it recommends to others: HSTS, CSP, X-Content-Type-Options, Referrer-Policy, frame-ancestors.
- [ ] Debug off in production; docs/OpenAPI exposure decided deliberately.
- [ ] HTTPS only; health endpoint reveals no internals.
