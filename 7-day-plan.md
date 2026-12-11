# BotCheck: 7-day plan

Mon 2026-12-07 → Sun 2026-12-13 · about 3–4 h/day · Linear Free · Claude Code + OpenSpec

Every day has four parts:
- **Build:** the OpenSpec changes to propose, apply and archive (IDs from `openspec-kickoff.md` §3).
- **Linear practice:** the Linear feature to learn by using it.
- **Support drill:** 15–20 minutes practising the Product Support Specialist side of the work.
- **Done when:** the checklist to finish before stopping for the day.

Every day ends the same way. Write a 3-line entry in `support-learnings-log.md` and post a short update in Slack `#botcheck-dev`.

---

## Day 1 · Mon 2026-12-07 · Set up the company

**Goal:** the workspace, repo and tooling are ready, and the first change is merged through the full loop.

**Build**
- Create the GitHub repo `botcheck` (public) and copy in `CLAUDE.md`.
- `openspec init` (Claude Code), then paste the project context.
- Change **01-bootstrap-project**: FastAPI skeleton, `/healthz`, pytest, GitHub Actions CI.

**Linear practice**
- Set up the workspace, the 2 teams (BOT, SUP), statuses, labels and templates (`linear-workspace-setup.md` §1–4).
- Create the initiative **Launch BotCheck v1** and the project **BotCheck MVP** with 4 milestones.
- Write the PRD as a project document in Linear. Keep it to one page: problem, users, v1 scope, out of scope, success criteria.
- Create one BOT issue for each of changes 01–10. Set estimates and priorities and assign them to milestones.
- Turn on 1-week cycles starting Monday in Asia/Singapore and add the issues to Cycle 1.
- Connect GitHub and Slack. Optionally add the Linear MCP server to Claude Code.
- Ship BOT-1 using Linear's copied branch name, with `Fixes BOT-1` in the PR, and watch the status move on its own.

**Support drill:** read the pricing page and the Free plan limits. In the log, write a 3-sentence answer to
"Why can't I create new issues?" for a customer who has hit the 250-issue cap.

**Done when**
- [ ] BOT-1 is merged and shows **Done** without me moving it manually
- [ ] The PRD doc is linked to the project and the 4 milestones have target dates
- [ ] Cycle 1 holds changes 01–05 at least

---

## Day 2 · Tue 2026-12-08 · Scanner core (milestone M1)

**Build**
- **02-add-safe-fetcher**: URL validation, SSRF guard (block private, loopback, link-local and metadata IPs, re-checked
  after redirects), 10 s timeout, maximum 5 redirects, honest User-Agent, response size cap.
- **03-add-robots-check**: fetch and parse robots.txt; report disallow rules, sitemap and AI-crawler directives
  (for example GPTBot, ClaudeBot, CCBot and Google-Extended).

**Linear practice**
- Split 02 into 2–3 sub-issues (only where it helps, because sub-issues count toward the 250 cap).
- Add a **Blocks** relation: 02 blocks 03–06.
- Build 2 custom views: "My open bugs" and "This cycle, by milestone".
- Use only Cmd/Ctrl+K and keyboard shortcuts for one hour.

**Support drill:** write a short help-centre article, "Why BotCheck says 'scan blocked'", and save it in the repo `docs/`.

**Done when**
- [ ] Unit tests pass for SSRF cases (localhost, 10.x, 169.254.169.254, redirect to a private IP)
- [ ] M1 milestone marked complete, with a short project update posted (status: On track / At risk)

---

## Day 3 · Wed 2026-12-09 · Signals

**Build**
- **04-add-security-headers-check**: HSTS, CSP, X-Frame-Options or frame-ancestors, X-Content-Type-Options,
  Referrer-Policy and Permissions-Policy.
- **05-add-bot-protection-signals**: a `signatures.json` file with a rule set built from public vendor docs (headers,
  cookie names, script hosts), plus a "source URL" field for every rule.
- **06-add-challenge-and-rate-limit-detection**: recognise 403, 429 and 503 challenge pages and `Retry-After` / `RateLimit-*`
  headers, then report them and stop.

**Linear practice**
- File 3 bugs you find while testing against real sites using the **Bug report** template, with good repro steps.
- Practise triage on your own bugs: accept one, mark one as a duplicate, decline one with a reason.

**Support drill:** read Linear's changelog and launch news from this week. Note 3 new things a customer might ask about
and how you'd explain each one.

**Done when**
- [ ] 10 well-known public sites scanned without errors (record the results in a test fixture)
- [ ] Every signature rule has a public source URL

---

## Day 4 · Thu 2026-12-10 · Score and results UI (milestone M2)

**Build**
- **07-add-scoring-and-report**: a weighted 0–100 score with one "what this means / what to do" sentence per finding.
- **08-add-results-ui**: Jinja2 + HTMX form and results page, JSON export, mobile-friendly.

**Linear practice**
- Write a **project update** (the weekly-style written update) and post it to Slack.
- Check cycle progress. Are you behind? Move one lower-priority item out of the cycle on purpose and write why in a comment.
- Try Pulse and progress reports and note what each one tells a manager.

**Support drill:** rewrite the 5 most confusing finding explanations so a non-engineer understands them. This is
practice in written clarity.

**Done when**
- [ ] A full scan → score → results page works locally
- [ ] M2 milestone complete

---

## Day 5 · Fri 2026-12-11 · Public beta (milestone M3)

**Build**
- **09-add-abuse-protection**: per-IP rate limit on BotCheck itself, a short result cache and a request log without personal data.
- **10-add-report-a-problem-link**: link to a simple form (Google Form or email) for the v1 feedback channel.
- Deploy to a free tier (choose one on Day 1 and check its current free-tier limits).

**Linear practice**
- Invite 5–10 testers (friends, ex-colleagues, Slack contacts).
- Set up **Customers** in Linear: one customer per tester or company.
- Every piece of feedback becomes a **SUP** issue in Triage, created by hand to simulate a support queue, and is linked
  to the customer as a **customer request**.

**Support drill:** send testers a short, friendly welcome message with what to try and how to report problems.

**Done when**
- [ ] The live URL works, and the "Report a problem" link reaches me
- [ ] At least 3 testers invited, and M3 milestone complete

---

## Day 6 · Sat 2026-12-12 · Support queue day

**Build:** fix the top bugs from the beta. Each fix uses the OpenSpec flow if behaviour changes, or a direct fix if it's a small bug.

**Linear practice: triage drill**
- Work the SUP Triage queue: reproduce → accept or decline → merge duplicates → move to BOT for engineering work, or
  answer and resolve in SUP.
- Link several customer requests to a single BOT issue and check how the request count shows up.
- Try **Linear Agent** (or Claude Code through the Linear MCP) to summarise the triage queue or draft issue descriptions.
  Note what worked and what didn't.

**Support drill:** reply to every tester in writing: acknowledge → what I found → what happens next → when.
Save the 2 best replies to `03_interview-prep/support-exercises/` as real examples.

**Done when**
- [ ] SUP Triage is empty (everything accepted, declined or merged)
- [ ] Every tester who reported something has had a reply

---

## Day 7 · Sun 2026-12-13 · Ship v1 and retro (milestone M4)

**Build:** tag `v1.0.0`, archive any OpenSpec changes still open, write the README and a public changelog entry.

**Linear practice**
- Close out Cycle 1: check the cycle graph and see which issues will roll into Cycle 2 on Monday.
- Final project update. Mark the project **Completed** (or leave it open with a reason).
- Create the **Feedback widget** project in Planned state, using `backlog/feedback-widget.md` as its project doc.
- Export the workspace data (CSV) and look at what an export contains.

**Support drill:** write the retro in Notion: what Linear made easy, what confused me, and the 5 support questions I'd
expect from customers like me. Turn it into a 1-page public build log.

**Done when**
- [ ] v1 live, with the changelog posted
- [ ] Retro written, with the top 3 learnings copied into `support-learnings-log.md`
- [ ] Final issue count recorded (target: under 120 of 250)

---

## After the week: use it for the interview

- Bring it up in the hiring manager round as evidence of hands-on Linear use and of fixing problems end to end.
  Ask `story-coach` to turn it into a STAR story from **my own written notes** (put them in `00_inputs/career-notes/`).
- If there's a practical support round, the `support-learnings-log.md` answers are ready-made practice.
