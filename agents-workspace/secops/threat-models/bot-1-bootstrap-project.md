# Threat model: bot-1-bootstrap-project (BOT-1)

Date: 2026-12-13. Gate 1. Reviewed: proposal, design, tasks, `specs/app-bootstrap/spec.md`.

## 1. What the change touches

| Area | Detail |
|---|---|
| Inputs | HTTP `GET /healthz`, `GET /` from the public Internet (via tunnel). Env vars `HOST`, `PORT`. |
| Outbound requests | None from the app. `cloudflared` makes an outbound connection to Cloudflare. |
| Logs | uvicorn access and error logs (default format). |
| Storage | None. |
| Secrets | Cloudflare `cert.pem` (from `tunnel login`), tunnel credentials `<UUID>.json`, real `config.yml`. |
| Deps and CI | `fastapi`, `uvicorn`, `pytest`, `httpx`, `ruff`; GitHub Actions workflow. |
| UI output | Static root page. No scanned data, so no XSS surface yet. |

SSRF, challenge bypass and scanner rules are not in play: no fetch code exists.

## 2. Threats

| ID | Scenario | Impact | Likelihood | Severity |
|---|---|---|---|---|
| T1 | Tunnel credential file is committed. The tunnel credentials file is named `<UUID>.json`, but the planned ignore pattern `cloudflared*.json` does not match it. `cert.pem` (account-wide zone access) has no ignore entry. A copy into `deploy/cloudflared/` would show up as untracked, not ignored. | Anyone can run a tunnel for Ralph's hostname or manage the zone's DNS. | Medium | **Medium** (high impact, but real files live in `~/.cloudflared/`) |
| T2 | uvicorn default access log records client address and full request path with query string. Behind the tunnel the address is 127.0.0.1, but with `HOST=0.0.0.0` or any later change, real IPs and URLs reach the logs. | Breaks "no personal data in logs" before the scanner (which receives user URLs) exists. Bad habit baked into the skeleton. | Medium | **Medium** |
| T3 | uvicorn trusts `X-Forwarded-*` from 127.0.0.1 by default (`--proxy-headers`, `forwarded-allow-ips`). cloudflared connects from 127.0.0.1, so uvicorn rewrites the client address from headers. This contradicts design decision 7 ("no proxy-header trust"). | Spoofable client IP is inherited by the later rate-limit change. | Low now, higher later | **Low** |
| T4 | FastAPI exposes `/docs`, `/redoc` and `/openapi.json` by default. These go public through the tunnel. | Information disclosure of routes. Low value now, but it is an undecided default. | High | **Low** |
| T5 | GitHub Actions: default token permissions, tags instead of commit SHAs, or a future `pull_request_target`. | Token abuse or workflow tampering from a fork PR. | Low | **Medium** |
| T6 | Unpinned dependencies (`fastapi`, `uvicorn`, `httpx`) and no vulnerability check. | Supply-chain drift, unnoticed CVE. | Low | **Low** |
| T7 | Tunnel ingress has no catch-all rule, or other dev processes share the exposed port. The public hostname forwards to whatever listens on `127.0.0.1:8000` (for example `uvicorn --reload` or another dev server after a port clash). | Unintended local service exposed publicly. | Low | **Low** |
| T8 | Ralph's real hostname, tunnel ID or account email committed in README or example config. | Privacy leak, easier targeting of the tunnel. | Low | **Low** |
| T9 | Public root page ships with no security headers, while BotCheck recommends them to others. No Cloudflare Access or rate limit while the tunnel is live. | Credibility gap; unauthenticated public endpoint on a dev laptop (bounded by two static routes). | Medium | **Low** |
| T10 | `HOST=0.0.0.0` accepted silently. | LAN exposure. Operator opt-in, already the stated design. | Low | **Low** (accepted) |

No critical or high findings.

## 3. Security scenarios to add to the spec

Add to `specs/app-bootstrap/spec.md` (WHEN/THEN) via `/opsx:update`:

1. **Tunnel config hygiene (replace the `.gitignore` clause).**
   - WHEN a file named `<UUID>.json`, `cert.pem`, `credentials*.json` or `config.yml` is placed under `deploy/cloudflared/` or `.cloudflared/`
   - THEN `git status` does not list it, and `git check-ignore` matches it
   - Suggested patterns: `.cloudflared/`, `*.pem`, `deploy/cloudflared/*` with `!deploy/cloudflared/config.example.yml`, `deploy/**/credentials*.json`.
2. **No personal data in logs.**
   - WHEN a request with a query string such as `/healthz?x=secret` is served
   - THEN no log line contains the query string or a client IP address
   - Implementation hint: `access_log=False` or a custom log format. Test with `caplog` or a captured stream.
3. **No proxy-header trust.**
   - WHEN a request carries `X-Forwarded-For` or `CF-Connecting-IP`
   - THEN the app ignores them (documented run command passes `--no-proxy-headers`)
4. **API docs decision.**
   - WHEN a client requests `/docs`, `/redoc` or `/openapi.json`
   - THEN the response is 404 (or the spec states they are intentionally public)
5. **Tunnel template catch-all.**
   - WHEN `config.example.yml` is inspected
   - THEN its last ingress rule is `service: http_status:404` and it uses only placeholders (no real hostname, tunnel ID or account email)
6. **CI least privilege.**
   - WHEN the workflow file is inspected
   - THEN it declares `permissions: contents: read`, triggers on `pull_request` (not `pull_request_target`), and pins third-party actions to a full commit SHA or an exact version
7. **README safety notes.**
   - WHEN the tunnel section is read
   - THEN it says to run the tunnel only while testing, to stop `cloudflared` afterwards, not to use `--reload` while exposed, and that `cert.pem` and the credentials file must never be committed or shared

## 4. Tasks needing a secops consult

- 1.2: log configuration and run command (T2, T3, T4).
- 3.2: workflow file (T5). Quick review before the PR opens.
- 5.1: `.gitignore` patterns and template content (T1, T7, T8). Run `git check-ignore -v` on sample filenames.
- 5.3: Ralph runs the tunnel. Agents must not run `cloudflared tunnel login` or touch the Cloudflare account.

Follow-ups outside this change (suggest to pm): Cloudflare Access or a rate limit before the first scanner change is exposed through the tunnel; `pip-audit` in CI; security headers on the root page in the web UI change.

## 5. Verdict

**NEEDS-SPEC-CHANGES.** Nothing blocks the design. Scenarios 1 and 2 are required (T1, T2). Scenarios 3 to 7 are recommended and cheap; estimated added effort about 1.5 hours.
