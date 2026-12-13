---
description: Product manager reviews the Linear backlog with devops and secops and recommends what to build next
argument-hint: [optional focus, e.g. "feature requests only" or "current milestone"]
---

Run a backlog review using an **agent team**. Read `claude-agent-teams.md` and `agents-workspace/README.md` first. Focus (optional): $ARGUMENTS

You are the team lead. Do not rank issues or write the recommendation yourself. Wait for teammates.

## Steps
1. Spawn three teammates by name, each using its agent type:
   - `product-manager`: "Run the backlog review described in your definition for team BOT in Linear. Message `devops` for feasibility and `secops` for risk on your top candidates, wait for both replies, then write agents-workspace/pm/recommendations/<today>_next-up.md and update Linear priorities with [PM] comments. Report the top 3."
   - `devops`: "Stay available. Answer feasibility questions from `product-manager` in under 150 words. Do not edit code or start building."
   - `secops`: "Stay available. Answer risk questions from `product-manager` in under 150 words. Do not edit anything outside agents-workspace/secops/."
2. Wait for `product-manager` to finish. If devops or secops has not replied to it, nudge them.
3. Read the recommendation file and give Ralph a short summary: top 3 (BOT key, reason, effort, risk), anything deferred, and the questions Ralph must answer.
4. Name the recommended next change and the commands to start it: `/opsx:propose`, then `/ship-change <change-name>`.
5. Ask all three teammates to shut down. List any Linear issues created this session (max 3).

No implementation happens in this command.
