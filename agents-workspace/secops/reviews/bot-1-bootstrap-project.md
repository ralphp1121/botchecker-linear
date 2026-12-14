# Security review: bot-1-bootstrap-project (BOT-1)

Date: 2026-12-14. Gate 2. Commits reviewed: 4a7f710 and 68ffc5f (head) on `ralph/bot-1-bootstrap-project-fastapi-skeleton-healthz`.
Inputs: code in `src/`, `.github/workflows/ci.yml`, `.gitignore`, `deploy/cloudflared/config.example.yml`, `README.md`, QA report `agents-workspace/devops/qa-reports/bot-1-bootstrap-project.md`, threat model `agents-workspace/secops/threat-models/bot-1-bootstrap-project.md`.
I read the code and ran read-only `git check-ignore`. I did not run the tests myself; I rely on the QA report (20 passed, with control tests proving the log and proxy-header checks can fail).

## Verdict: PASS-WITH-NOTES

Update at 68ffc5f: N1 is fixed (`ci.yml:16-17` `persist-credentials: false`, plus a test). The 68ffc5f delta touches only `ci.yml`, one test and `tasks.md`. Only low findings remain.

No critical or high findings. Task 5.3 (Ralph runs the tunnel) is not yet done and is outside this review's code scope; see "Before 5.3".

## Threat model closure

| ID | Status | Evidence |
|---|---|---|
| T1 credentials committed | Closed | `.gitignore:10-14`. `git check-ignore -v` matches `<uuid>.json`, `cert.pem`, `credentials.json`, `config.yml` under `deploy/cloudflared/` and `.cloudflared/`. Template is not ignored. |
| T2 personal data in logs | Closed | `src/botcheck/server.py:31` `access_log=False`. QA test with `x=secret` plus control test. |
| T3 proxy-header trust | Closed | `server.py:31` `proxy_headers=False`. QA test plus control. |
| T4 docs exposed | Closed | `src/botcheck/main.py:7-12` all three URLs set to `None`; 404 test. |
| T5 CI privilege | Closed | `ci.yml:3-9` `pull_request` and `push: main` only, `contents: read`. Actions pinned to SHAs (`ci.yml:15-16`). |
| T6 dependency drift | Open (low) | See L2. |
| T7 catch-all, shared port | Closed | `config.example.yml:10` catch-all 404; README safety notes lines 120-126. |
| T8 real hostname committed | Closed | Template and README use placeholders only. |
| T9 headers, no access control | Open (low, accepted) | See L3. |
| T10 HOST=0.0.0.0 | Accepted | |

## Findings

| # | Severity | Location | Finding | Fix |
|---|---|---|---|---|
| N1 (FIXED in 68ffc5f) | Medium | `.github/workflows/ci.yml:15` | `actions/checkout` keeps the token in `.git/config` for later steps (default `persist-credentials: true`). Nothing later needs it, and the job runs repo code (`pip install -e`, `pytest`). Requested at consult; not applied. | Add `with: persist-credentials: false` to the checkout step. Not a blocker; fix in this PR or the next CI change. |
| L1 | Low | `src/botcheck/server.py:31` | `log_level` is left at the uvicorn default. Startup lines print host and port only, which is fine now. Future changes that log scanned URLs must not reuse the uvicorn logger with full URLs. | Carry the "no full URLs in logs" rule into the safe-fetch change review. No action now. |
| L2 | Low | `pyproject.toml:10-20` | Lower bounds only, no lockfile, no `pip-audit` in CI. | Follow-up chore: add `pip-audit` step and decide on pinning before the scanner change adds more dependencies. |
| L3 | Low | `src/botcheck/main.py:30-37` | Root page sends no security headers, and the public tunnel has no rate limit or Access. Bounded by two static routes and no outbound calls. | Add headers in the web UI change. Add Cloudflare Access or a rate limit before the first scanner change is reachable through the tunnel. |
| L4 | Low | `src/botcheck/server.py:19` | `int(env.get("PORT"))` raises a bare `ValueError` on bad input. Operator-supplied, no security impact. | Optional: friendlier error. |
| L5 | Info | QA report item 15 | Tests were not run with the network disabled. No test makes outbound calls (loopback only). | None. |

## Checklist items applied

- Outbound requests: not applicable, no fetch code in this change.
- Untrusted input and output: no scanned data rendered; root page is a static string.
- Data and logging: pass (T2).
- Signatures: not applicable.
- Abuse protection: deferred by design (decision 7); proxy headers ignored so the later change starts from a safe default.
- Supply chain and CI: pass with N1 and L2.
- Secrets: no secrets in diff or fixtures; `.env` ignored.
- Hosting and headers: docs off; `/healthz` returns only `{"status":"ok"}`. Headers deferred (L3).

## Before 5.3 (Ralph runs the tunnel)

Pre-flight for Ralph, no agent action needed:
1. Confirm `git status` is clean and nothing is listening on `127.0.0.1:8000` except `python -m botcheck` (no `--reload`).
2. Run `cloudflared tunnel login` and `tunnel create` outside the repo directory so `cert.pem` and `<UUID>.json` land in `~/.cloudflared/`.
3. Put the real config at `~/.cloudflared/config.yml`; keep the catch-all rule.
4. After the check, stop `cloudflared`. Do not leave the tunnel running unattended until abuse protection ships.
5. Do not paste the hostname, tunnel ID or credentials into Linear comments or the PR.
