---
description: Run the devops + secops agent team on one approved OpenSpec change (threat model, implement, QA, security review, PR, deploy gate)
argument-hint: <change-name, e.g. bot-2-safe-fetcher>
---

Ship the OpenSpec change `$ARGUMENTS` using an **agent team**. Read `claude-agent-teams.md` and `agents-workspace/README.md` first.

You are the team lead. Do not implement, review or write to the Linear issue yourself. Wait for teammates to finish each step before moving on.

## Preconditions (stop and tell Ralph if any fails)
- `openspec/changes/$ARGUMENTS/` exists with proposal, specs and tasks. If not: run `/opsx:propose` first.
- The folder name starts with a Linear key (`bot-n-...`) and `mcp__linear` can read that issue.
- Working tree is clean and you are on the branch named by the Linear issue (or Ralph has said to create it).

## Step 1. Gate 1: threat model (secops)
Spawn a teammate named `secops` using the `secops` agent type. Prompt: "Threat-model the OpenSpec change at openspec/changes/$ARGUMENTS/. Write agents-workspace/secops/threat-models/$ARGUMENTS.md and comment on the Linear issue as specified in your definition. Report your verdict."
When it reports, summarise for Ralph: verdict, top threats, and the security scenarios it wants added.
**Stop and ask Ralph to approve the spec** (and to fold in the security scenarios with `/opsx:update` if needed). Do not continue until Ralph says the spec is approved.

## Step 2. Implement and QA (devops, with secops on call)
Spawn a teammate named `devops` using the `devops` agent type. Prompt: "Ralph has approved openspec/changes/$ARGUMENTS/. Implement it following your definition: consult secops (teammate `secops`) before security-relevant tasks, keep CI green, write the QA report to agents-workspace/devops/qa-reports/$ARGUMENTS.md, update Linear, then message secops to start the security review. Do not open the PR until secops has no BLOCK. Do not deploy."
Wait for devops to report. Do not do its work yourself.

## Step 3. Gate 2: security review (secops)
Message `secops` to review the diff against `main`, the QA report and the threat model, and write `agents-workspace/secops/reviews/$ARGUMENTS.md`. If the verdict is `BLOCK`, relay the findings to `devops`, wait for fixes and re-review. Repeat until the verdict is `PASS` or `PASS-WITH-NOTES`. If it loops more than twice, stop and ask Ralph.

## Step 4. PR
Tell `devops` to open the PR (`Fixes BOT-n`), confirm CI is green, and comment on the issue.

## Step 5. Deploy gate (always ask)
Show Ralph: QA result, security verdict (with any notes), PR link, CI status, and the deploy target from `agents-workspace/devops/runbook.md`. If the host is TBD, say so and stop.
End with this question on its own line: "Approve deploying `$ARGUMENTS` to production?"
Only after an explicit yes: tell `devops` to deploy per the runbook and log it.

## Step 6. Wrap up
Ask both teammates to shut down. Remind Ralph to merge the PR, run `/opsx:archive`, and comment "Spec archived: openspec/specs/<capability>" on the Linear issue. List any Linear issues the agents created this session (max 3).
