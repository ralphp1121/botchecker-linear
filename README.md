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

---

## Run locally

Needs Python 3.12.

```sh
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python -m botcheck
```

In another terminal:

```sh
curl -i localhost:8000/healthz   # 200 and {"status":"ok"}
```

`python -m botcheck` listens on `127.0.0.1:8000` only. Set `HOST` and `PORT` to change that
(for example `PORT=9000 python -m botcheck`). Do not set `HOST=0.0.0.0` unless you want other
machines on your network to reach the app.

It is the same as this uvicorn command, with the safe defaults kept in `src/botcheck/server.py`:

```sh
uvicorn botcheck.main:app --host "${HOST:-127.0.0.1}" --port "${PORT:-8000}" \
  --no-proxy-headers --no-access-log
```

- `--no-proxy-headers`: the app ignores `X-Forwarded-*` and `CF-Connecting-IP`.
- `--no-access-log`: the access log would record client IPs and query strings, so it stays off.
- `/docs`, `/redoc` and `/openapi.json` are turned off and return 404.

### Test and lint

```sh
pytest
ruff check .
ruff format --check .
```

Tests need no internet access. They start a local server on `127.0.0.1` only.

---

## Expose via Cloudflare Tunnel

Use this to reach the app from outside your LAN while testing. `cloudflared` connects out to Cloudflare
and forwards traffic to `http://127.0.0.1:8000`, so the app stays bound to loopback and no inbound port is opened.
Needs a domain whose DNS is on Cloudflare. Steps follow the
[Cloudflare guide](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/do-more-with-tunnels/local-management/create-local-tunnel/)
(checked 2026-12-14).

1. Install: `brew install cloudflared`
2. Log in (opens a browser; creates `~/.cloudflared/cert.pem`): `cloudflared tunnel login`
3. Create the tunnel (creates `~/.cloudflared/<TUNNEL_ID>.json`; note the ID): `cloudflared tunnel create botcheck`
4. Point a hostname at it: `cloudflared tunnel route dns botcheck <YOUR_HOSTNAME>`
5. Create `~/.cloudflared/config.yml` from `deploy/cloudflared/config.example.yml`. Replace every `<PLACEHOLDER>`.
   Keep the last rule, `service: http_status:404`.
6. Start the app (`python -m botcheck`), then in another terminal: `cloudflared tunnel run botcheck`
7. Check from outside your LAN (for example a phone on mobile data): `curl -i https://<YOUR_HOSTNAME>/healthz`

### Safety notes

- Run the tunnel only while you are testing. Stop `cloudflared` (Ctrl+C) when you are done.
- Do not use `--reload` (or any dev server) while the app is exposed. Whatever listens on `127.0.0.1:8000` is public.
- Never commit or share `cert.pem` or the tunnel credentials file (`<TUNNEL_ID>.json`). Keep the real
  `config.yml` in `~/.cloudflared/`, not in the repo. `.gitignore` covers `.cloudflared/`, `*.pem` and
  `deploy/cloudflared/*` (except the template) as a safety net.
- Do not put your real hostname, tunnel ID or account email in files that are committed.
- There is no login or rate limit on the app yet. Only `/` and `/healthz` exist, and the app makes no outbound requests.
