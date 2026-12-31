# Agent team workspace

Three agents work on BotCheck: **product-manager (pm)**, **devops**, **secops**. Definitions live in `.claude/agents/`. Commands: `/triage-backlog` and `/ship-change <change-name>`. Team mechanics: `claude-agent-teams.md`.

## Ownership (no overrides)

| Area | pm | devops | secops |
|---|---|---|---|
| `src/`, `tests/`, CI, `signatures.json`, dependency files | read | **write** | read |
| `agents-workspace/pm/**` | **write** | read | read |
| `agents-workspace/devops/**` | read | **write** | read |
| `agents-workspace/secops/**` | read | read | **write** |
| `openspec/changes/**` | read | tick `tasks.md` boxes only | read |

Cross-agent requests go through `SendMessage`, never by editing another agent's files. This is enforced by the agent prompts, not by tool permissions (Claude Code cannot scope tools to a path). Check `git status` after a run if you want to confirm.

## Who talks to whom

- **pm → devops:** "Can you build X in 2–3 hours? What does it depend on?"
- **pm → secops:** "What is the risk of X? What security work does it add?"
- **devops → secops:** consult before any security-relevant task; request gate 2 when QA passes.
- **secops → devops:** blockers and fixes from gate 2.
- **Everyone → lead (main session):** status, blockers, anything needing Ralph.

## Severity scale (secops)

| Severity | Meaning | Effect |
|---|---|---|
| critical / high | Exploitable SSRF, challenge bypass, personal data in logs, secret leak, auth or injection flaw | **Blocks deploy**; fix and re-review, or Ralph overrides in writing |
| medium | Weak control, defence-in-depth gap | Fix soon; PASS-WITH-NOTES |
| low | Hardening, hygiene | Note or follow-up |

## Linear protocol (all agents, via the Linear MCP)

- **Tag every comment** with the role: `[PM]`, `[DevOps]`, `[Security]`.
- **Allowed on existing BOT issues:** comment, change status, labels and links (PR, OpenSpec change folder). Read statuses and labels with `RetrieveEntities` (team statuses) / `ListIssueLabels` first. Never guess names.
- **Labels:** reuse the team's existing ones: Role (PM, DevOps, Security, Support), Type (Bug, Feature, Improvement, Chore, Docs), Area, Source. Role records who owns or raised the issue. See `linear-workspace-setup.md`.
- **Creating issues:** search for duplicates first, then use the matching template.
  - secops: "Security finding" (Role: Security, Type: Bug)
  - devops: "Bug report" or "DevOps change" (Role: DevOps)
  - pm: "Feature request" (Role: PM, Type: Feature)
  - **Max 3 new issues per session across all agents** (Free plan caps the workspace at 250). Check with the lead first and tell Ralph about each one. Beyond the cap, put it in a comment.
- **Priority:** pm owns priority and ordering. devops and secops suggest priority in a comment. Urgent is reserved for a security finding that blocks a deploy.

### Tracking events

| Event | Linear update |
|---|---|
| Change starts | Status In Progress, `[DevOps]` comment with the OpenSpec change path |
| Gate 1 done | `[Security]` comment: verdict + link to threat model |
| QA fails | `[DevOps]` comment listing failing scenarios; status stays In Progress |
| Security finding | `[Security]` comment (severity, file, fix). New issue only if it is not part of the open change and the cap allows |
| Gate 2 done | `[Security]` comment: PASS / PASS-WITH-NOTES / BLOCK |
| PR opened | Status In Review, PR link, QA result |
| Merged | Done (GitHub magic word `Fixes BOT-n`) |
| Deployed | `[DevOps] Deployed` comment with commit and date |
| Archived | Ralph comments "Spec archived: openspec/specs/<capability>" |

## Rules that never change

- No feature code before Ralph approves the spec.
- No merge and no production deploy without Ralph's explicit yes.
- Scanner hard rules from `CLAUDE.md` apply to every change.

## Support drills (support-sim)

A fourth role, outside the delivery team. It writes `agents-workspace/support-sim/**`, `support-learnings-log.md`,
and throwaway `sim/` branches. Rules: `support-sim/README.md`. `devops` and `secops` join a drill only when Ralph asks,
read-only.
