# Linear workspace setup for BotCheck (Free plan)

Retrieval dates: pricing page 2026-12-07. Docs pages were read from stored copies dated 2026-10-26/27 (re-check on Day 1).
**(inference)** = not yet checked against a Linear source.

## 0. Free plan limits to design around

- Free gives unlimited members, **2 teams**, **250 issues** and a 10 MB file upload limit, plus the agent platform, Linear Agent and Loops.
  [pricing](https://linear.app/pricing.md)
- Once you're over 250 issues you can't create new ones. [billing and plans](https://linear.app/docs/billing-and-plans)
- **Included in Free:** issues, projects, cycles and initiatives; customer requests; API and webhooks; import and export;
  triage; Pulse; progress reports; MCP access. [pricing](https://linear.app/pricing.md)
- **Not included in Free:** Issue SLAs, triage rules, Insights, Dashboards, Releases, guest accounts, Slack intake,
  email intake and web forms. [pricing](https://linear.app/pricing.md)
  → That's why BotCheck's v1 feedback uses a form I triage by hand, and v2 builds its own intake through the API.

**Issue budget for the week: about 90** (BOT about 60, SUP about 30). Archived or deleted issues may not count toward
the cap. Check this and log what you find **(inference)**.

## 1. Workspace and teams

| Team | Key | Purpose |
|---|---|---|
| BotCheck Product | `BOT` | Engineering and product work: features, bugs, chores |
| BotCheck Support | `SUP` | Customer-facing queue: tester feedback, questions, bug reports before they're confirmed |

Enable **Triage** on both teams. Set each team's timezone to **Asia/Singapore** (Team settings → General). Cycle start times use it.

## 2. Workflow statuses

Linear keeps fixed status *categories* (Backlog / Unstarted / Started / Completed / Canceled), but you can add and rename
statuses inside each category **(inference)**.

- **BOT:** Triage · Backlog · Todo · In Progress · In Review · Done · Canceled · Duplicate
- **SUP:** Triage · Backlog · Investigating · Waiting on customer · Resolved · Canceled · Duplicate

## 3. Labels

Create these as workspace labels **(inference: label groups)**:
- **Type:** Bug · Feature · Improvement · Chore · Docs
- **Area:** scanner · scoring · ui · infra · linear-api
- **Source:** self · tester · support

## 4. Issue templates

**Bug report (BOT and SUP)**
```
**URL scanned:**
**Steps to reproduce:**
1.
**Expected:**
**Actual:**
**Environment:** browser / OS / local or production
**Evidence:** screenshot, JSON export, log line
**Customer impact:** who is affected, workaround?
```

**Feature request (BOT)**
```
**Problem (in the customer's words):**
**Who asked:** (link customer requests)
**Proposed change:**
**Out of scope:**
**OpenSpec change ID:**
```

**Support ticket (SUP)**
```
**Customer:**
**What they asked:**
**What I checked:**
**Answer / next step:**
**Linked BOT issue:**
```

## 5. Initiative, project and milestones

- **Initiative:** Launch BotCheck v1
- **Project:** BotCheck MVP (lead: me; target date 2026-12-13), with the PRD as a project document
  - M1 Scanner core: 2026-12-08
  - M2 Score + results UI: 2026-12-10
  - M3 Public beta: 2026-12-11
  - M4 v1 shipped: 2026-12-13
- **Project (Planned):** Feedback widget, created on Day 7 from `backlog/feedback-widget.md`

Post a **project update** at the end of Days 2, 4 and 7.

## 6. Cycles

- Cycles last 1 to 8 weeks, with a team-wide start day, and begin at 12:01 AM in the team's timezone.
  [cycles docs](https://linear.app/docs/use-cycles.md)
- Settings: **1 week, starting Monday, no cooldown.** Cycle 1 runs 2026-12-07 → 2026-12-13.
- Open issues generally roll over to the next cycle. Issues moved to backlog, triage or canceled don't carry over.
  Completed cycles keep snapshots of their graphs. [cycles docs](https://linear.app/docs/use-cycles.md)

## 7. Integrations

**GitHub** [docs](https://linear.app/docs/github.md)
- Link issues through the branch name (Linear's "Copy git branch name", Cmd/Ctrl+Shift+.), a magic word plus the issue ID
  in the PR title or description, or a commit message.
- Closing words (fix, close, resolve…) move the issue to the "merged" status. Non-closing words (ref, part of…)
  update it along the way. "relates to" links with no status change.
- Defaults: the issue moves to **In Progress** when a PR opens and **Done** when it merges. Configure this under
  Settings → Workflows & automations, and add **In Review** for "review requested".
- The GitHub docs don't say whether the integration is on Free. The pricing page lists "Integrations" as included.
  Confirm on Day 1 **(inference)**.

**Slack**
- Channels `#botcheck-dev` (BOT notifications) and `#botcheck-support` (SUP notifications).
- Try creating an issue from a Slack message **(inference: check whether this works on Free)**.
  Slack *intake* is a paid feature. [pricing](https://linear.app/pricing.md)

**Linear MCP + Claude Code**
- Free includes MCP access. [pricing](https://linear.app/pricing.md) Docs: https://linear.app/docs/mcp
- Add it: `claude mcp add --transport http linear https://mcp.linear.app/mcp`, then authenticate in the browser.
- Use it so Claude Code can read the current BOT issue, comment on it, and move it to In Review.

## 8. Customers and customer requests

- One **customer** for each tester or company. Each piece of feedback becomes a SUP issue linked as a **customer request**.
  [pricing: customer requests included](https://linear.app/pricing.md)
- When several testers ask for the same thing, link all their requests to one BOT issue and check how the
  count appears in prioritisation **(inference)**.
