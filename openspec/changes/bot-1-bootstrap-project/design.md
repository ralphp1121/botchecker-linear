# Design

## Context

Greenfield: the repo has docs, OpenSpec config and an agent team, but no app code or CI. Stack is fixed in CLAUDE.md (Python 3.12, FastAPI, pytest, ruff, GitHub Actions). See proposal.md for motivation and scope; specs/app-bootstrap/spec.md for requirements.

## Goals / Non-Goals

**Goals:**
- Smallest app that later changes can extend without restructuring.
- Safe defaults: nothing listens beyond loopback unless the operator opts in.
- Tunnel setup that cannot leak credentials through git.

**Non-Goals:**
- Process supervision or running `cloudflared` as a service.
- Any proxy-header trust logic.

## Decisions

1. **`src/` layout with `pyproject.toml` and plain `pip`.** Package `botcheck` lives in `src/botcheck/`; `main.py` holds the FastAPI `app`. Install with `pip install -e ".[dev]"`. Alternative: `uv`. Rejected for now: one fewer tool for a 7-day project. Open for Ralph to change.
2. **Host/port via env, read at launch.** Run command: `uvicorn botcheck.main:app --host ${HOST:-127.0.0.1} --port ${PORT:-8000} --no-proxy-headers --no-access-log`. The app is created with `docs_url=None, redoc_url=None, openapi_url=None`, so `/docs`, `/redoc` and `/openapi.json` return 404. The access log is off because it records client IPs and query strings (no personal data in logs). A small `python -m botcheck` entry point may wrap this so defaults live in one place. Alternative: hard-code the CLI flags in the README. Rejected: defaults would drift from the spec.
3. **Tunnel is an ingress path only.** `cloudflared` connects outbound to Cloudflare and forwards to `http://127.0.0.1:8000`. The app stays on loopback, so no inbound port is opened. Alternative: bind `0.0.0.0` and port-forward. Rejected: exposes the app to the LAN and breaks the safe default.
4. **Secrets stay out of git.** Only `deploy/cloudflared/config.example.yml` is committed. `.gitignore` adds `.cloudflared/`, `*.pem`, `deploy/cloudflared/*` with the exception `!deploy/cloudflared/config.example.yml`, and `deploy/**/credentials*.json`. Tunnel credentials are named `<UUID>.json`, so the `deploy/cloudflared/*` rule is what catches them. The real config lives in `~/.cloudflared/config.yml`. The template uses placeholders only and its last ingress rule is `service: http_status:404`.
5. **CI.** One workflow on `pull_request` (and push to `main`), never `pull_request_target`, with `permissions: contents: read`: checkout, `actions/setup-python` 3.12 with pip cache, `pip install -e ".[dev]"`, `ruff check .`, `pytest`. Third-party actions are pinned to a full commit SHA or an exact version.
6. **Tests.** `TestClient` from FastAPI, no network. `httpx` is a dev dependency because `TestClient` needs it.
7. **Forwarded headers deferred.** Trusting `X-Forwarded-*` and `CF-Connecting-IP` matters for per-IP rate limiting, so it belongs to the abuse-protection change. Follow-up, not implemented here. Until then the app must not use client IP for any decision, and uvicorn runs with `--no-proxy-headers` so it does not trust these headers from the tunnel on 127.0.0.1.

## Risks / Trade-offs

- [Public tunnel exposes the app before abuse protection exists] → Only `/healthz` and `/` exist; no outbound fetching. Ralph can stop `cloudflared` at any time. Re-check before any scanner change merges.
- [Credentials committed by accident] → `.gitignore` entries plus a `git status` check in the verification step.
- [Tunnel steps need Ralph's Cloudflare account] → Setup is a Ralph-run, guided step; the agent does not run login or touch the account unasked.
- [Behind the tunnel, all requests appear from 127.0.0.1] → Accepted for now; see decision 7.
