## What this repo is
BotCheck: a free web app that scans one public URL and reports bot-traffic readiness (robots.txt and AI crawlers,
security headers, public bot-protection signals, challenge and rate-limit detection, 0–100 score with plain-English
explanations). Built by Ralph in 7 days (2026-12-07 → 2026-12-13) as a solo-founder simulation managed in Linear.

## How we work
1. **Spec first.** Every behaviour change goes through OpenSpec: propose → Ralph reviews → apply → archive.
   Don't write feature code without an approved change in `openspec/changes/`.
2. **One change = one Linear issue.** Change folder names start with the issue key (`bot-12-security-headers`).
   Branch name = Linear's copied branch name. PR title or description includes `Fixes BOT-12`.
3. **Linear MCP** (if connected): read the BOT issue before starting, comment with a short summary when the PR opens,
   and never create more than 3 issues in a session without asking (the Free plan caps the workspace at 250 issues).
4. **Small changes**, each shippable in 2–3 hours. If a change grows, split it and propose the rest separately.
5. **Tests with every change.** Use pytest, keep network calls mocked in unit tests, and keep CI green before asking for review.

## Agent teams
Before creating or managing a Claude agent team, read `claude-agent-teams.md` and follow it.

Three roles are defined in `.claude/agents/`: `product-manager`, `devops`, `secops`. Each writes only to its own folder under `agents-workspace/` (devops also owns `src/`, `tests/` and CI). Ownership, handoffs, severity scale and the Linear protocol are in `agents-workspace/README.md`.
- `/triage-backlog`: pm ranks the Linear backlog, consults devops and secops, recommends the next change. No code.
- `/ship-change <change-name>`: secops threat model → Ralph approves spec → devops implements and QA-tests → secops review → PR → Ralph approves deploy.
- Agents tag Linear comments `[PM]` / `[DevOps]` / `[Security]`. All agents together create at most 3 issues per session.
- Never merge or deploy without Ralph's explicit yes.

## Stack
Python 3.12 · FastAPI · httpx · Jinja2 + HTMX · pytest · ruff · GitHub Actions.

## Hard rules for the scanner
- **Passive and polite:** at most about 5 outbound requests per scan, 10 s timeout, no retry loops, honest User-Agent.
- **Never bypass a challenge, CAPTCHA, block or rate limit.** Detect it, report it, stop.
- **SSRF guard on every outbound request**, including after each redirect: block private, loopback, link-local and cloud metadata IPs.
- **Public signals only:** every rule in `signatures.json` must cite a public `source_url`. No proprietary or employer knowledge.
- **No personal data in logs.**

## Writing style for user-facing text
Plain English for non-experts. Every finding answers "what this means" and "what to do" in one sentence each.
Short sentences, no jargon without a one-line explanation.

## Support drills
`/simulate-bug` runs a Linear support drill with `support-sim` (see `agents-workspace/support-sim/README.md`).
Drills change no product behaviour, so they need no OpenSpec change or product issue. Merging a drill PR into its
`sim/` base branch still needs Ralph's explicit yes. Do not read `agents-workspace/support-sim/sealed/`.
