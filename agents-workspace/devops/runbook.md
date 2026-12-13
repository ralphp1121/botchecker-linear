# Deploy runbook

**Status: host not chosen.** BotCheck is meant to run on a free tier. Until Ralph picks a host and a deploy change is specced, the devops agent must stop at the deploy gate.

## To fill in (as its own OpenSpec change, e.g. `bot-n-deploy-pipeline`)
- Host and plan: <TBD, e.g. Render / Fly.io / Railway / Cloud Run>
- Production URL: <TBD>
- Deploy trigger: manual command, or auto-deploy on merge to `main` (Ralph decides)
- Required env vars and where secrets live (never in the repo)
- Health check: `GET /healthz` returns 200
- Smoke test after deploy: scan a known public URL and confirm a score is returned

## Deploy steps
1. Confirm: PR merged or approved, CI green, QA report READY, security review PASS or PASS-WITH-NOTES, Ralph's explicit yes.
2. <TBD: deploy command>
3. Run the health check and smoke test.
4. Append a row to `deploy-log.md`. Comment `[DevOps] Deployed` on the Linear issue.

## Rollback
1. <TBD: redeploy previous release>
2. Re-run the health check.
3. Log the rollback in `deploy-log.md` and comment on the Linear issue. Tell Ralph.

## Never
- Deploy without Ralph's approval in the current session.
- Put secrets in the repo, logs or Linear comments.
