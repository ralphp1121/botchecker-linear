# QA report: bot-1-bootstrap-project (BOT-1)

Date: 2026-12-14. Reviewed commit: 68ffc5f. Branch: `ralph/bot-1-bootstrap-project-fastapi-skeleton-healthz`. Python 3.12.16 (Homebrew), fastapi 0.168.0, uvicorn 0.57.0, pytest 9.2.0, ruff 0.17.7.

**Status: NOT READY for PR.** Local QA passes. Still open: secops gate 2, CI green on a real PR (scenarios marked PENDING), and task 5.3 (Ralph).

## Scenario coverage

| # | Spec scenario | Test | Result | Notes |
|---|---|---|---|---|
| 1 | Health endpoint: healthy app | `test_healthz.py::test_healthz_returns_ok` | pass | Also curl: 200, `{"status":"ok"}` |
| 2 | Root page: visiting the root | `test_healthz.py::test_root_names_botcheck` | pass | |
| 3 | Local-only binding: no host configured | `test_server.py::test_bind_defaults_to_loopback_8000`, `test_launch_config_is_safe` | pass | Manual: `lsof` shows `127.0.0.1:8000 (LISTEN)` |
| 4 | Host and port: port override | `test_server.py::test_bind_port_override`, `test_bind_host_override`, `test_bind_empty_values_use_defaults` | pass | Manual: `PORT=9000 python -m botcheck` listens on `127.0.0.1:9000`, healthz 200 |
| 5 | Tunnel config: template only | `test_repo_files.py::test_template_points_at_loopback_and_ends_with_404_catch_all` | pass | |
| 6 | Tunnel config: credential files ignored | `test_repo_files.py::test_credential_files_are_ignored_and_template_is_tracked` | pass | Temp git repo; 9 sample paths ignored; only `.gitignore` and the template show in `git status -uall`. Also checked by hand with `git check-ignore -v` in the real repo |
| 7 | Safe tunnel template: contents | `test_repo_files.py::test_template_uses_placeholders_only` (+ test 5) | pass | |
| 8 | No personal data in logs | `test_server.py::test_no_query_string_or_client_ip_in_logs` | pass | Real uvicorn on loopback. No `x=secret`, no `HTTP/1.1` access line, no client `ip:port`. Control test `test_control_access_log_would_leak_query_string` proves the check can fail |
| 9 | Proxy headers not trusted | `test_server.py::test_forwarded_headers_are_ignored` | pass | App sees `127.0.0.1` despite `X-Forwarded-For` and `CF-Connecting-IP`. Control `test_control_proxy_headers_would_be_trusted` shows uvicorn defaults would trust them. `--no-proxy-headers` is in the README (`test_readme_documents_run_and_tunnel`) |
| 10 | API docs not exposed | `test_healthz.py::test_docs_endpoints_return_404` | pass | Manual curl: 404 on all three |
| 11 | Run documentation: following the README | `test_repo_files.py::test_readme_documents_run_and_tunnel` | pass | Ran install, `python -m botcheck`, curl as written |
| 12 | Run documentation: tunnel safety notes | `test_repo_files.py::test_readme_tunnel_safety_notes` | pass | Text check only |
| 13 | CI: pull request opened | `test_repo_files.py::test_ci_runs_python_312_lint_and_tests` | PENDING | Workflow content verified. The real run needs a PR. Cannot be observed before the PR exists |
| 14 | CI least privilege | `test_repo_files.py::test_ci_least_privilege`, `test_ci_actions_are_pinned_to_commit_sha`, `test_ci_checkout_does_not_persist_credentials` | pass | `permissions: contents: read`, `persist-credentials: false` on checkout, triggers `pull_request` and push to `main` only, both actions pinned to full SHA (checkout v7.0.1, setup-python v7.1.0, resolved via `gh api`) |
| 15 | Tests need no network | all tests | pass, with caveat | No test makes an outbound call. Two test modules use `127.0.0.1` only. I did not run `pytest` with the network disabled |

## Secops consult points applied

- 1.2: log test captures real stdout/stderr (covers `uvicorn.access` and `uvicorn.error`); docs 404 test present.
- 3.2: `persist-credentials: false`, SHAs commented with versions, `pull_request` and push only.
- 5.1: `git check-ignore -v` run on `<uuid>.json`, `cert.pem`, `config.yml`, `.cloudflared/x` (all ignored); `config.example.yml` not ignored.

## Command output summary

- `pytest`: 21 passed, 1 warning (1.4 s).
- `ruff check .`: All checks passed.
- `ruff format --check .`: 43 files already formatted. (CI also runs this; the spec only requires `ruff check` and `pytest`.)
- `pip install -e ".[dev]"` on a fresh Python 3.12 venv: succeeds.

## Manual checks

- `python -m botcheck`, then `curl -i localhost:8000/healthz`: `HTTP/1.1 200 OK`, body `{"status":"ok"}`.
- `/` returns 200. `/docs`, `/redoc`, `/openapi.json` return 404.
- `lsof -iTCP:8000`: listening on `127.0.0.1` only.
- Sent `GET /healthz?x=secret` with `X-Forwarded-For`: server log shows only startup and shutdown lines.
- `git check-ignore -v` and `git status -uall` with sample `<UUID>.json`, `cert.pem`, `credentials.json`, `config.yml` under `deploy/cloudflared/` and `.cloudflared/`: all ignored, template still untracked-visible (new file) and not ignored.
- cloudflared commands in the README compared with Cloudflare's "Create a locally-managed tunnel" guide (page dated 2026-10-13). They match. I did not install or run `cloudflared`.

## Open issues and known gaps

1. **Task 5.3 pending (Ralph).** Tunnel setup and `curl https://<hostname>/healthz` from outside the LAN. Not done by agents, by design.
2. **CI not yet observed on GitHub.** Needs the PR. Task 3.2 stays unticked until it is green.
3. **Secops consults** for 1.2, 3.2, 5.1 were requested by message on 2026-12-14. Reply status is recorded in the lead report.
4. **Deprecation warning:** Starlette says `TestClient` with `httpx` is deprecated and suggests `httpx2`. The spec lists `httpx`, so I kept it. Suggest a small follow-up chore (low priority) before it becomes an error.
5. **Dependencies have lower bounds only**, no lockfile and no `pip-audit` (secops T6 follow-up, outside this change).
6. **Environment:** Python 3.12 was not installed on this machine. I installed `python@3.12` with Homebrew. Not a repo change.
7. `HOST=0.0.0.0` is accepted silently (secops T10, accepted). The optional one-line warning was not added.
