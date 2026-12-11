# OpenSpec kickoff for BotCheck

Use this with Claude Code in the `botcheck` repo. Commands can differ between OpenSpec versions, so check §1 first.

## 1. Install and initialise

```bash
node -v                                   # OpenSpec needs a recent Node (20.19+ per community guides)
npm install -g @fission-ai/openspec@latest
cd botcheck
openspec init                             # pick Claude Code when prompted; creates openspec/
```

Then type `/` in Claude Code and see which OpenSpec commands appear:
- **Newer versions (OPSX):** `/opsx:explore`, `/opsx:propose`, `/opsx:apply`, `/opsx:archive`
- **Older versions:** `/openspec:proposal`, `/openspec:apply`, `/openspec:archive`

The loop for every change: **propose → review the spec → apply → PR (`Fixes BOT-n`) → merge → archive.**

Source: https://github.com/Fission-AI/OpenSpec (retrieved 2026-12-07)

## 2. Project context (paste this where `openspec init` asks for project context, or into the first `/opsx:explore`)

```
Project: BotCheck — a free web app that scans one public URL and reports bot-traffic readiness.

Users: small-site owners, indie devs, e-commerce/marketing folks who are not security experts.

v1 capabilities:
- safe-fetch: fetch a user-supplied URL safely (SSRF guard, timeouts, redirect + size caps, honest User-Agent)
- robots: parse robots.txt; report disallow rules, sitemaps, AI-crawler directives
- security-headers: check HSTS, CSP, frame-ancestors/X-Frame-Options, X-Content-Type-Options, Referrer-Policy, Permissions-Policy
- bot-signals: detect publicly documented bot-protection/CDN/WAF signals from headers, cookies, script hosts,
  using a versioned signatures.json where every rule cites a public source URL
- challenge-detection: recognise challenge/block/rate-limit responses and stop (never bypass)
- scoring: 0–100 weighted score; every finding has a plain-English "what this means / what to do"
- web-ui: form + results page + JSON export (Jinja2 + HTMX), mobile-friendly
- abuse-protection: per-IP rate limit on BotCheck itself, short result cache, no personal data in logs

Stack: Python 3.12, FastAPI, httpx, Jinja2 + HTMX, pytest, ruff. CI on GitHub Actions. Deployed on a free tier.

Constraints:
- Passive and polite only: max ~5 outbound requests per scan, 10 s timeout, no retry loops, never attempt to bypass a challenge.
- Public signals only; no proprietary or employer knowledge.
- Each OpenSpec change maps to exactly one Linear issue (BOT-n). Change folder names start with the issue key, e.g. bot-4-security-headers.
- Keep changes small enough to ship in 2–3 hours.

Out of scope for v1: accounts, scan history, scheduled scans, PDF export, bulk scans, Linear feedback widget (v2).
```

## 3. v1 changes, in order

Create one BOT issue for each change on Day 1. Replace `n` with the real issue number when you propose.
Each seed is a starting prompt for `/opsx:propose`. Review the generated spec before you `apply`.

| # | Change | Day | Milestone | Seed for `/opsx:propose` |
|---|---|---|---|---|
| 01 | `bot-n-bootstrap-project` | 1 | M1 | FastAPI skeleton with `/healthz`, pytest + ruff, GitHub Actions CI on PRs, README run instructions. |
| 02 | `bot-n-safe-fetcher` | 2 | M1 | Fetch a user URL safely. Scenarios: reject non-http(s); reject hostnames resolving to private/loopback/link-local/metadata IPs, including after each redirect; max 5 redirects; 10 s timeout; 2 MB body cap; UA `BotCheck/0.1 (+repo URL)`. |
| 03 | `bot-n-robots-check` | 2 | M1 | Fetch and parse robots.txt. Report: present/absent, disallow rules for `*`, sitemaps, and rules for AI crawlers (GPTBot, ClaudeBot, CCBot, Google-Extended). Scenario: no robots.txt → finding "none found", not an error. |
| 04 | `bot-n-security-headers` | 3 | M2 | Check the six headers; each finding = pass/warn/fail + one-sentence explanation + fix hint. |
| 05 | `bot-n-bot-signals` | 3 | M2 | `signatures.json` (versioned) with rules matching header names, cookie names and script hosts; each rule has `vendor`, `type`, `match`, `source_url`. Report detected signals with confidence (low/medium/high). Unit test: every rule has a source_url. |
| 06 | `bot-n-challenge-detection` | 3 | M2 | Recognise 403/429/503 challenge pages and `Retry-After` / `RateLimit-*` headers. Scenario: when challenged, mark scan "limited", explain why, stop further requests. |
| 07 | `bot-n-scoring-report` | 4 | M2 | Weighted 0–100 score across robots / headers / signals / challenge; JSON report schema; every finding has `what_it_means` and `what_to_do` text. |
| 08 | `bot-n-results-ui` | 4 | M2 | Form → results page (Jinja2 + HTMX), score badge, findings grouped by category, JSON download, mobile-friendly, accessible labels. |
| 09 | `bot-n-abuse-protection` | 5 | M3 | Per-IP rate limit (e.g. 10 scans / 10 min), 10-min result cache per URL, structured logs without IPs or full URLs' query strings. |
| 10 | `bot-n-report-a-problem` | 5 | M3 | Footer + results-page link "Report a problem" to the v1 feedback form; prefill the scanned URL in the link. |

**After v1 (backlog):** `bot-n-feedback-widget` (see `backlog/feedback-widget.md`).

## 4. How OpenSpec and Linear fit together

| OpenSpec | Linear |
|---|---|
| Change proposal (`proposal.md`) | One BOT issue, with a link to the change folder in the issue description |
| `tasks.md` checklist | Stays in the repo. Don't mirror every task as a sub-issue, because of the 250-issue cap |
| `/opsx:apply` starts | Issue → In Progress (automatic when the PR opens) |
| PR opened with `Fixes BOT-n` | Issue → In Review (if configured) |
| PR merged | Issue → Done (automatic) |
| `/opsx:archive` | Add a short comment on the issue: "Spec archived: openspec/specs/<capability>" |
| Bug found during apply | New BOT issue from the **Bug report** template. Fix it directly if behaviour doesn't change |
