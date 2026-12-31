# Support drills

Run with `/simulate-bug` (or `/simulate-bug merge` / `link`). `devops` and `secops` join only when Ralph asks.

## Guardrails
- Team BOT only. Drill issue titles start with `[SIM]`. At most one new issue per drill, within the 3-per-session cap.
- Drill branches start with `sim/`. Work in a temporary `git worktree` so Ralph's working tree is untouched.
- The only file a drill commits is `agents-workspace/support-sim/drills/<drill-id>.md`, on a drill branch.
- Branch names, commit messages and PR text contain no issue ID or magic word except what the variant calls for.
- `sealed/` is git-ignored. Only support-sim reads it (enforced by prompts, not by permissions).

## Merge drills
Push `sim/base-<drill-id>` from `main` and target the drill PR at it, never at `main`.
**Unverified:** that Linear's default merge automation fires for a non-default base branch. Before the first merge drill,
run a control: the same setup with `Fixes BOT-n`. If that issue does not reach Done either, stop and tell Ralph.
The control uses that drill's one issue.

## Cleanup
1. Close any open drill PR first (canceling an issue can close linked open PRs).
2. Set the drill issue to Canceled with a `[SIM]` comment.
3. Delete the `sim/` branches and the temporary worktree. Keep the sealed file for review.

## Spoiler risk
Permission prompts from a teammate show in the lead session and may show the planted text.
