# BOT-1: Bootstrap BotCheck + Cloudflare Tunnel access

## Context
BOT-1 ("Bootstrap project: FastAPI skeleton, /healthz, pytest, CI", status Todo, branch `ralph/bot-1-bootstrap-project-fastapi-skeleton-healthz`) is change 01 of v1. Done when CI is green on a PR and `/healthz` returns 200. Ralph also wants the app reachable from the Internet via a Cloudflare **named tunnel** on their own domain. Decision: fold this into BOT-1 as a small task group (no new Linear issue). Only `/healthz` and a root page exist at this stage, so exposing it carries no scanner/SSRF risk yet.

Repo rules (CLAUDE.md): spec first via OpenSpec (propose -> Ralph reviews -> apply -> archive); no feature code before approval; change folder `openspec/changes/bot-1-bootstrap-project` (issue key, not `<n>` placeholder); PR says `Fixes BOT-1`; pytest with mocked network; ruff; CI green. Current state: repo has docs, `openspec/config.yaml`, empty `openspec/changes` and `specs`; no app code, no `cloudflared` installed. Currently on branch `chore/openspec-init` (clean).

## Steps
0. **Save this plan** as `openspec_plan_temp/bot-1-bootstrap-plan.md` inside the botcheck repo root (`06_practice-project/botcheck/openspec_plan_temp/`). Verbatim copy of this file. This is the first action once plan mode ends, since plan mode only allows editing the plan file. Not committed unless Ralph asks; I'll confirm whether to add it to `.gitignore`.
1. **Branch**: from `main` (or after chore branch merges) create `ralph/bot-1-bootstrap-project-fastapi-skeleton-healthz`.
2. **Linear**: set BOT-1 to In Progress; comment that the change also covers Cloudflare Tunnel access.
3. **OpenSpec propose** (skill `openspec-propose`) -> `openspec/changes/bot-1-bootstrap-project/` with proposal, design, specs, tasks. Capability `app-bootstrap`. Proposal names BOT-1 and states out of scope: scanner logic, auth, rate limiting, Docker, production tunnel hardening (Cloudflare Access/WAF), deployment to a free tier.
   - Spec scenarios: `GET /healthz` returns 200 + `{"status":"ok"}`; app binds to `127.0.0.1` by default (tunnel connects locally; never `0.0.0.0` by default); `HOST`/`PORT` via env; README documents local run and tunnel run.
   - Design notes: tunnel is an ingress path only (`cloudflared` -> `http://127.0.0.1:8000`); tunnel credentials and `config.yml` never committed (`.gitignore` entries); only a `deploy/cloudflared/config.example.yml` template is committed; trust `X-Forwarded-*`/`CF-Connecting-IP` is deferred to the abuse-protection change (note as a follow-up, not implemented).
   - Tasks (each <= 2 h): (a) project scaffold: `pyproject.toml`, `src/botcheck/main.py` (FastAPI app, `/healthz`), (b) tests `tests/test_healthz.py` with `TestClient`, (c) ruff config + `.github/workflows/ci.yml` (Python 3.12, install, ruff check, pytest, on PRs), (d) README run instructions, (e) tunnel task group: `deploy/cloudflared/config.example.yml`, `.gitignore` additions, README "Expose via Cloudflare Tunnel" section.
4. **Pause for Ralph's review/approval** of the change. (Optionally run secops threat-model per `/ship-change`; small enough to just ask Ralph.)
5. **Apply** (`openspec-apply-change`) after approval: implement tasks a-e, run locally.
6. **Tunnel setup (Ralph runs, I guide)**: `brew install cloudflared`; `cloudflared tunnel login`; `cloudflared tunnel create botcheck`; `cloudflared tunnel route dns botcheck <hostname>`; fill local `~/.cloudflared/config.yml` from the example; `cloudflared tunnel run botcheck`. Needs from Ralph: the domain/hostname. I will not run auth steps or touch Cloudflare account without asking.
7. **PR** with `Fixes BOT-1`, comment on Linear with summary, wait for green CI. Never merge without Ralph's yes. Archive change after merge and remind Ralph to comment "Spec archived: openspec/specs/app-bootstrap".

## Critical files
- New: `pyproject.toml`, `src/botcheck/__init__.py`, `src/botcheck/main.py`, `tests/test_healthz.py`, `.github/workflows/ci.yml`, `deploy/cloudflared/config.example.yml`, `openspec/changes/bot-1-bootstrap-project/*`
- Edit: `README.md` (run + tunnel sections), `.gitignore` (`.cloudflared/`, `cloudflared*.json`, `config.yml` under deploy)

## Verification
- `ruff check .` and `pytest` pass locally; CI green on PR.
- `uvicorn botcheck.main:app --host 127.0.0.1 --port 8000` then `curl -i localhost:8000/healthz` -> 200.
- After tunnel setup: `curl -i https://<hostname>/healthz` from outside the LAN -> 200.
- `git status` shows no tunnel credentials/config staged.

## Open items for Ralph
- Hostname/domain for the tunnel.
- Confirm Python 3.12 and package manager (default: `uv`-less, plain `pip` + `pyproject.toml`).
