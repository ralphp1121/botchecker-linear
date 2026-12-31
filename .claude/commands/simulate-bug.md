---
description: Run a Linear support drill. support-sim plants a fault and coaches; Ralph diagnoses.
argument-hint: [merge | link]
---

Run a support drill. Family (optional): $ARGUMENTS. Read `agents-workspace/support-sim/README.md` first.

You are the team lead. **Do not read `agents-workspace/support-sim/sealed/`, the drill branches or the drill PR**, and do not diagnose.

1. Check `gh auth status` and that the Linear MCP responds. Stop if either fails.
2. Spawn one teammate named `support-sim` using the `support-sim` agent type: "Plant phase. Family: $ARGUMENTS (pick one if empty)."
3. If it asks to merge a drill PR, show Ralph the PR number and base branch only, and end with: "Approve merging drill PR #<n> into <base>?" Relay only an explicit yes.
4. Give Ralph the ticket. Then wait.
5. When Ralph says "hint", ask `support-sim` for the next level and relay it unchanged.
6. **Only if Ralph asks** for a second opinion: spawn `devops` and `secops` as teammates. Give each the ticket and Ralph's notes, not the cause. Prompt: "Read-only. Propose one theory for this ticket, say what evidence would disprove it, and challenge the other's theory. Do not open agents-workspace/support-sim/, change anything, or comment on Linear."
7. When Ralph gives his diagnosis and customer reply, pass both to `support-sim` for the Score phase, then Clean up.
8. Ask all teammates to shut down.
