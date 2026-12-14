# DevOps workspace

Owner: **devops** agent. Only this agent writes here (and in `src/`, `tests/`, CI).

- `qa-reports/<change-name>.md`: every spec scenario → test → pass/fail, plus command output and manual checks. Required before a PR.
- `deploy-log.md`: append-only record of each production deploy.
- `runbook.md`: how to deploy and roll back. Host is TBD until Ralph chooses one.

Other agents read these files but never edit them. See `../README.md` for the ownership table and Linear protocol.

## QA report template

```
# QA report: <change-name>  (BOT-n)
Date: YYYY-MM-DD · Commit: <sha> · Branch: <branch>

## Spec scenarios
| Scenario | Test | Result | Notes |
|---|---|---|---|

## Commands
- pytest: <pass/fail, counts>
- ruff check: <result>
- ruff format --check: <result>

## Manual checks
-

## Open issues / gaps
-

## Verdict
READY FOR SECURITY REVIEW / NOT READY
```
