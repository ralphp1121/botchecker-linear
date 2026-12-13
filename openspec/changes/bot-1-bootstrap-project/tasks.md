# Tasks

## 1. Project scaffold

- [ ] 1.1 Add `pyproject.toml` (Python 3.12, `fastapi`, `uvicorn`; dev: `pytest`, `httpx`, `ruff`) and `src/botcheck/__init__.py`; verify `pip install -e ".[dev]"` succeeds.
- [ ] 1.2 Add `src/botcheck/main.py` with the FastAPI app, `GET /healthz` and a minimal `GET /`, plus a launch path that reads `HOST`/`PORT` (defaults `127.0.0.1`/`8000`); verify `curl -i localhost:8000/healthz` returns 200 with `{"status":"ok"}` and the socket is bound to 127.0.0.1.

## 2. Tests

- [ ] 2.1 Add `tests/test_healthz.py` using `TestClient`: `/healthz` returns 200 and `{"status":"ok"}`, `/` returns 200 and names BotCheck; verify `pytest` passes with no network.
- [ ] 2.2 Add a test for the HOST/PORT defaults and overrides; verify `pytest` passes.

## 3. Lint and CI

- [ ] 3.1 Add ruff config to `pyproject.toml`; verify `ruff check .` passes.
- [ ] 3.2 Add `.github/workflows/ci.yml` (Python 3.12, install, `ruff check`, `pytest`, on pull requests); verify the workflow is green on the PR.

## 4. Documentation

- [ ] 4.1 Update `README.md` with install, local run (HOST/PORT) and test commands; verify the commands run as written.

## 5. Cloudflare Tunnel access

- [ ] 5.1 Add `deploy/cloudflared/config.example.yml` (ingress to `http://127.0.0.1:8000`, placeholder tunnel ID and hostname) and `.gitignore` entries for tunnel credentials and real config; verify `git status` shows no credential files after copying the template to a real config.
- [ ] 5.2 Add the README "Expose via Cloudflare Tunnel" section (`brew install cloudflared`, `tunnel login`, `tunnel create botcheck`, `tunnel route dns`, config from the template, `tunnel run`); verify each command matches current Cloudflare docs.
- [ ] 5.3 Ralph runs the tunnel setup, guided by the README (needs hostname); verify `curl -i https://<hostname>/healthz` from outside the LAN returns 200.

## Workflow follow-up

- Open the PR with `Fixes BOT-1`; comment on BOT-1 in Linear; wait for green CI.
- Do not merge without Ralph's yes.
- After merge, archive the change and remind Ralph to comment "Spec archived: openspec/specs/app-bootstrap".
