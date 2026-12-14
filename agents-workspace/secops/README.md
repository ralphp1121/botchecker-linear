# SecOps workspace

Owner: **secops** agent. Only this agent writes here. It never edits code or specs.

- `security-checklist.md`: BotCheck-specific checks, from the hard rules in `CLAUDE.md`.
- `threat-models/<change-name>.md`: **gate 1**, before Ralph approves the spec.
- `reviews/<change-name>.md`: **gate 2**, before deploy. Verdict: PASS / PASS-WITH-NOTES / BLOCK.

Other agents read these files but never edit them. See `../README.md` for the severity scale and Linear protocol.

## Threat model template

```
# Threat model: <change-name>  (BOT-n)
Date: YYYY-MM-DD

## What the change touches
-

## Threats
| # | Scenario | Impact | Likelihood | Severity |
|---|---|---|---|---|

## Security scenarios to add to the spec
- WHEN ... THEN ...

## Tasks needing a secops consult
-

## Verdict
READY / NEEDS-SPEC-CHANGES
```

## Review template

```
# Security review: <change-name>  (BOT-n)
Date: YYYY-MM-DD · Commit: <sha>

## Findings
| # | Severity | File:line | Issue | Fix |
|---|---|---|---|---|

## Checklist items not applicable
-

## Verdict
PASS / PASS-WITH-NOTES / BLOCK
```
