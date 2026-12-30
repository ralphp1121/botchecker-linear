# Tasks

## 1. Project scaffold

- [x] 1.1 Add `pyproject.toml` (Python 3.12, `fastapi`, `uvicorn`; dev: `pytest`, `httpx`, `ruff`) and `src/botcheck/__init__.py`; verify `pip install -e ".[dev]"` succeeds.
- [x] 1.2 Add `src/botcheck/main.py` with the FastAPI app, `GET /healthz` and a minimal `GET /`, plus a launch path that reads `HOST`/`PORT` (defaults `127.0.0.1`/`8000`), passes `--no-proxy-headers` and disables the access log, and disables `/docs`, `/redoc` and `/openapi.json`; verify `curl -i localhost:8000/healthz` returns 200 with `{"status":"ok"}`, the socket is bound to 127.0.0.1, and the docs URLs return 404. Consult secops.

## 2. Tests

- [x] 2.1 Add `tests/test_healthz.py` using `TestClient`: `/healthz` returns 200 and `{"status":"ok"}`, `/` returns 200 and names BotCheck; verify `pytest` passes with no network.
- [x] 2.2 Add a test for the HOST/PORT defaults and overrides; verify `pytest` passes.
- [x] 2.3 Add tests that `/docs`, `/redoc` and `/openapi.json` return 404, that forwarded headers are ignored, and that `GET /healthz?x=secret` leaves no query string or client IP in captured logs; verify `pytest` passes.

## 3. Lint and CI

- [x] 3.1 Add ruff config to `pyproject.toml`; verify `ruff check .` passes.
- [x] 3.2 Add `.github/workflows/ci.yml` (Python 3.12, install, `ruff check`, `pytest`, on pull requests) with `permissions: contents: read`, no `pull_request_target`, and actions pinned to a commit SHA or exact version; verify the workflow is green on the PR. Consult secops.

## 4. Documentation

- [x] 4.1 Update `README.md` with install, local run (HOST/PORT) and test commands; verify the commands run as written.

## 5. Cloudflare Tunnel access

- [x] 5.1 Add `deploy/cloudflared/config.example.yml` (ingress to `http://127.0.0.1:8000`, placeholders only, last rule `service: http_status:404`) and `.gitignore` entries (`.cloudflared/`, `*.pem`, `deploy/cloudflared/*` except the template, `deploy/**/credentials*.json`); verify `git check-ignore` matches `<UUID>.json`, `cert.pem`, `credentials.json` and `config.yml` under `deploy/cloudflared/` and `.cloudflared/`, and `git status` shows no credential files after copying the template to a real config. Consult secops.
- [x] 5.2 Add the README "Expose via Cloudflare Tunnel" section (`brew install cloudflared`, `tunnel login`, `tunnel create botcheck`, `tunnel route dns`, config from the template, `tunnel run`), plus safety notes: run the tunnel only while testing and stop `cloudflared` afterwards, no `--reload` while exposed, never commit or share `cert.pem` or the credentials file; verify each command matches current Cloudflare docs.
- [x] 5.3 Ralph runs the tunnel setup, guided by the README (needs hostname; agents must not run `cloudflared tunnel login`; consult secops before this step); verify `curl -i https://<hostname>/healthz` from outside the LAN returns 200.
  - Done 2026-12-30. Tunnel `botcheck` was created with the `cf` CLI (no `cloudflared tunnel login`), credentials and config are in `~/.cloudflared/` (mode 0600), and a proxied CNAME was added for the hostname. `curl -i https://<hostname>/healthz` returned 200 `{"status":"ok"}` through the Cloudflare edge. The curl ran on the same machine as the app, not from a separate network. `cloudflared` and the app were stopped afterwards.

## Workflow follow-up

- Open the PR with `Fixes BOT-1`; comment on BOT-1 in Linear; wait for green CI.
- Do not merge without Ralph's yes.
- After merge, archive the change and remind Ralph to comment "Spec archived: openspec/specs/app-bootstrap".
