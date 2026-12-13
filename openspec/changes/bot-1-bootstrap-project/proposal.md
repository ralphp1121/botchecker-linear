# Proposal

Linear issue: **BOT-1** — Bootstrap project: FastAPI skeleton, /healthz, pytest, CI.

## Why

BotCheck has docs and OpenSpec config but no application code, tests or CI. Every later v1 change (safe-fetch, robots, scoring, web UI) needs a runnable app, a test setup and a green CI pipeline to build on. Ralph also wants the app reachable from the Internet through a Cloudflare named tunnel on their own domain, so early work can be shown and tested outside the LAN.

## What Changes

- Add a Python 3.12 / FastAPI project skeleton (`pyproject.toml`, `src/botcheck/`).
- Add `GET /healthz` returning 200 and `{"status":"ok"}`, plus a minimal root page.
- Add pytest with `TestClient` tests for `/healthz` and the root page.
- Add ruff config and a GitHub Actions workflow (Python 3.12, install, `ruff check`, `pytest`) that runs on pull requests.
- Bind to `127.0.0.1` by default; read `HOST` and `PORT` from the environment.
- Add Cloudflare Tunnel access as an ingress path: a committed `deploy/cloudflared/config.example.yml` template, `.gitignore` entries so tunnel credentials and real config are never committed, and README sections for local run and tunnel run.
- Folding tunnel access into BOT-1 is a decision already made; no new Linear issue.

## Capabilities

### New Capabilities
- `app-bootstrap`: the runnable app skeleton: health endpoint, default local-only binding, environment-based host/port config, documented local and Cloudflare Tunnel run instructions, and CI that gates pull requests.

### Modified Capabilities
<!-- none -->

## Impact

- New files: `pyproject.toml`, `src/botcheck/__init__.py`, `src/botcheck/main.py`, `tests/test_healthz.py`, `.github/workflows/ci.yml`, `deploy/cloudflared/config.example.yml`.
- Edited files: `README.md` (run and tunnel sections), `.gitignore`.
- New dependencies: `fastapi`, `uvicorn`; dev: `pytest`, `httpx` (for `TestClient`), `ruff`.
- External: a Cloudflare named tunnel and DNS record on Ralph's domain, set up by Ralph. Only `/healthz` and a root page exist, so exposure carries no scanner or SSRF risk at this stage.

## Out of Scope

- Scanner logic (safe-fetch, robots, headers, signals, scoring).
- Authentication and rate limiting.
- Docker.
- Production tunnel hardening (Cloudflare Access, WAF rules).
- Deployment to a free tier.
- Trusting `X-Forwarded-*` / `CF-Connecting-IP` headers (deferred to the abuse-protection change).
