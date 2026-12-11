# BotCheck: 7-day Linear practice project

**What it is:** a free web app. You paste a public URL and BotCheck reports how ready the site is for bot traffic:
robots.txt rules (including AI crawlers), security headers, visible bot-protection signals, challenge and
rate-limit behaviour, and a 0–100 score explained in plain English.

**Why I'm building it:** to run a small SaaS end to end in **Linear (Free plan)** as a solo founder, using a Product
team and a Support team, so I can answer Linear customer questions from first-hand use before the hiring manager round
(not before the week of 2026-12-14).

**Dates:** Mon 2026-12-07 → Sun 2026-12-13 (SGT). Budget: about 3–4 hours a day (assumption, so adjust the plan if not).

---

## Files in this folder

| File | Use it for |
|---|---|
| `7-day-plan.md` | Day-by-day plan: what to build, which Linear feature to practise, a support drill, and done criteria |
| `linear-workspace-setup.md` | Exact Linear setup: teams, statuses, labels, templates, project, milestones, cycle, integrations, issue budget |
| `openspec-kickoff.md` | How to install OpenSpec, the project context to paste in, and the ordered list of OpenSpec changes for v1 |
| `CLAUDE.md` | Instructions for Claude Code. Copy it into the root of the BotCheck code repo |
| `support-learnings-log.md` | Fill in daily: Linear friction, questions and "how I'd explain it to a customer". This is interview material |
| `backlog/feedback-widget.md` | v2 idea, parked: an in-app feedback form that creates Linear issues through the API |

## Day 1 quick start

1. Create a **public** GitHub repo called `botcheck`. Keep the code there, not inside this application workspace.
2. Copy `CLAUDE.md` into the repo root. Optionally copy the other `.md` files into `docs/`.
3. Install OpenSpec and initialise it (see `openspec-kickoff.md` §1), choosing Claude Code as the tool.
4. Set up Linear following `linear-workspace-setup.md`, then connect GitHub and Slack.
5. In Claude Code, paste the project context (`openspec-kickoff.md` §2), then propose change `01-bootstrap-project`.

## Scope

**In v1:** single-URL scan · robots.txt and AI-crawler rules · security headers · public bot-protection signals ·
challenge and rate-limit detection · score with plain-English explanations · results page · JSON export ·
SSRF and abuse protection · deployed on a free tier · "Report a problem" link.

**Out of v1 (backlog):** feedback widget wired to the Linear API (`backlog/feedback-widget.md`) · user accounts ·
scan history · scheduled re-scans · PDF export · bulk scans.

## Ground rules

- **Passive and polite only.** Make a handful of requests per scan, with timeouts, an honest User-Agent and no retries in a loop.
  Never try to get past a challenge or block. If a site challenges BotCheck, report that and stop.
- **Public signals only.** Detection rules come from public vendor docs and publicly visible headers, cookies and scripts.
  Nothing from my day job: no internal knowledge, code, customer names or data. BotCheck is independent of any vendor.
- **Linear Free limits:** 2 teams and 250 issues. Budget is about 90 issues for the week (see the setup file).

## Legend

**(inference)** marks a Linear detail I haven't checked against a Linear source yet. Check it during the week
and record what I find in `support-learnings-log.md`. Checking it is part of the practice.
