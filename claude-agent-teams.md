# Claude Code agent teams: reference

Source: https://code.claude.com/docs/en/agent-teams (retrieved 2026-12-13).
Condensed from the official docs. Re-check the source before relying on version-specific details.

**Use this file whenever creating or managing an agent team in this repo.**
Agent teams are **experimental**. Behaviour, flags and version notes may change.

---

## 1. Concepts

One session is the **team lead**. **Teammates** are separate Claude Code instances, each with its own context window. Teammates can message each other directly, and you can message any teammate.

| Component | Role |
|---|---|
| Team lead | Main session. Spawns teammates and coordinates work. Fixed for the session. |
| Teammates | Separate Claude Code instances working on assigned tasks. |
| Task list | Shared list of work items. States: pending, in progress, completed. Tasks can depend on others and show as blocked until those finish. |
| Mailbox | Messaging between agents. |

## 2. Teams vs subagents: pick the right tool

| | Subagents | Agent teams |
|---|---|---|
| Context | Own window; result returns to caller | Own window; fully independent |
| Communication | Report back to the caller | Teammates message each other directly |
| Coordination | Main agent manages everything | Self-coordination + shared task list |
| Best for | Focused tasks where only the result matters | Complex work needing discussion and collaboration |
| Token cost | Lower | Higher: each teammate is a separate Claude instance |

**Use a team for:**
- Research and review: teammates investigate different angles and challenge each other.
- New modules or features: each teammate owns a separate piece.
- Debugging with competing hypotheses.
- Cross-layer work: frontend, backend, tests, each owned by a different teammate.

**Don't use a team for:** sequential tasks, same-file edits, or work with many dependencies. Use one session or subagents. Teams add coordination overhead and use significantly more tokens.

## 3. Enable and configure

Already done in this repo (`.claude/settings.json`):

```json
{
  "env": { "CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS": "1" },
  "teammateMode": "auto"
}
```

- Teammates need an **interactive session**. With `-p` (including Agent SDK), Claude doesn't spawn teammates and named subagents run as ordinary subagents.
- **Side effect of enabling:** while teams are enabled, any subagent Claude launches **with a `name`** becomes a teammate, with no confirmation prompt. To get plain subagents back, set the env var to `"0"`. No restart is needed.
- Precedence: user-level `"0"` overrides a shell export. Project, local and `--settings` files can still set `"1"`. Managed settings apply last.

### Display modes (`teammateMode`)

| Value | Behaviour |
|---|---|
| `"auto"` | Split panes inside tmux or iTerm2. In-process elsewhere. |
| `"in-process"` | All teammates inside the main terminal. Works anywhere. |
| `"tmux"` | Panes in a separate tmux session. Copy the `View teammates` command into a second terminal. |
| `"iterm2"` | Use when panes don't open in iTerm2. Requires the `it2` CLI and **iTerm2 > Settings > General > Magic > Enable Python API**. |

- Per session: `claude --teammate-mode auto` (experimental flag, not in `--help`).
- tmux works best on macOS. In iTerm2, `tmux -CC` is the suggested entry point.
- Run `claude` *inside* tmux or iTerm2 for split panes.

## 4. Starting a team

Ask in natural language and say "agent team" or "teammates" explicitly. If Claude spawned subagents instead, ask again and request an agent team. The agent panel looks the same for both, so it doesn't prove a team formed.

```text
I'm designing a CLI tool that helps developers track TODO comments across
their codebase. Spawn three teammates to explore this from different angles:
one on UX, one on technical architecture, one playing devil's advocate.
```

**Name teammates in the spawn instruction** if you want predictable names. Otherwise the lead picks them.

### Choosing models

Order, first applicable wins:
1. The model named in your spawn prompt for that teammate.
2. The `model` in the subagent definition (`inherit` = the lead's model).
3. `CLAUDE_CODE_SUBAGENT_MODEL`, if set and not `inherit`.
4. The lead's current model.

- `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` skips sources 1 and 2 (v2.1.257+).
- Models are checked against any `availableModels` allowlist. A blocked model falls back to the lead's model.
- A teammate's model and fast mode are **fixed at spawn**.
- `teammateDefaultModel` was removed in v2.1.234. Name the model in the prompt instead.
- A teammate on the lead's model inherits the lead's effort level.

```text
Spawn 4 teammates to refactor these modules in parallel. Use Sonnet for each teammate.
```

### Plan-first teammates

Put the **lead** in plan mode first, then ask for the teammate. When the teammate finishes planning it sends a plan approval request to the lead. If you haven't changed its permission mode since spawn, Claude Code approves automatically. If you press `Shift+Tab` to put a running in-process teammate in plan mode, the lead reviews its plan instead.

## 5. Reusable roles: subagent definitions

Put reusable roles in `.claude/agents/<name>.md`. **Do not** hand-write or pre-author team config. There is no project-level team config file (`.claude/teams/teams.json` is not recognised).

```text
Spawn a teammate using the security-reviewer agent type to audit the auth module.
```

How a definition applies to a teammate:

| Field | Effect |
|---|---|
| `tools` | Limits the teammate to the listed tools (plus Read/Write/Edit if persistent memory is on). In-process teammates also get `SendMessage` and the Task tools. |
| `model` | Used in either mode when the spawn prompt names none. |
| `disallowedTools` | In-process: removed from the set. `SendMessage` and Task tools stay. |
| `effort` | In-process teammates only. |
| `autoCompactWindow` | In-process teammates only (v2.1.296+). |
| Body | In-process: **appended** to the default system prompt. Split-pane: **replaces** the default system prompt. |
| `skills` | **Not applied.** Teammates load skills from project and user settings. |
| `mcpServers` | Applied to split-pane teammates. In-process teammates use project and user settings. |

- Definitions in `.claude/agents/` are re-applied when a teammate is revived **only if you trusted the folder containing the agent file**. Trusting a parent folder doesn't count.
- If Claude messages an in-process teammate that has stopped, Claude Code brings it back in the same session.

## 6. Managing a running team

**In-process mode**
- Up/Down: select a teammate. Enter: open its transcript and message it. Escape: clear the selection, or interrupt the teammate's current turn while viewing it.
- `x` on a selected teammate stops it. `Ctrl+T` toggles the task list.
- Idle rows hide after 30 s once everyone is idle and reappear on the next turn. More than 3 idle rows collapse (for example `2 idle agents`). A hidden row means hidden, not stopped. Message the teammate by name to bring it back.
- While viewing a teammate: plain text and skills go to the teammate. Built-in commands go to the lead. `/compact`, `/clear` and `/rewind` act on the **lead's** conversation and ask you to confirm. `/model` and `/fast` don't run from this view.

**Split-pane mode:** click into a teammate's pane.

### Tasks
- Lead assigns: tell the lead which task goes to which teammate.
- Self-claim: a finished teammate takes the next unassigned, unblocked task. Claiming uses file locking, so there are no races.
- Teammates don't self-claim blocked tasks. You or the lead can still assign them.
- Completing a task unblocks its dependents automatically.
- Agents without the Task tools coordinate through messages only.

### Shutdown
```text
Ask the researcher teammate to shut down
```
The teammate can approve or reject with an explanation. It finishes its current request first, so shutdown can be slow. The team config directory is removed when the lead's session exits normally.

### Quality gates (hooks)
| Hook | Exit code 2 does… |
|---|---|
| `TeammateIdle` | Sends feedback and keeps the teammate working. |
| `TaskCreated` | Blocks task creation and sends feedback. |
| `TaskCompleted` | Blocks completion and sends feedback. |

Hook docs: https://code.claude.com/docs/en/hooks

## 7. Permissions

- **Cannot set per-teammate permission modes at spawn.** A new teammate starts with the lead's mode, including `bypassPermissions`.
- `Shift+Tab` cycles a running teammate's mode (while viewing it, for in-process).
- An in-process teammate not in plan mode runs in the lead's mode while the lead is in `acceptEdits`, `auto` or `bypassPermissions`. Switching the teammate to Manual doesn't change that. To make it ask first, switch the lead to Manual too.
- Lead in `dontAsk` means the teammate starts in Manual. For split-pane teammates this needs v2.1.317+.
- In-process teammates obey the lead's live allow/deny rules (`--allowedTools`, `--disallowedTools`, `--tools`).
- Split-pane teammates: `--disallowedTools` and `--tools` pass through (v2.1.309+). `--allowedTools` does **not**. Use `permissions.allow` via `--settings`, for example `claude --settings '{"permissions":{"allow":["Bash(npm *)"]}}'`.
- Teammate permission prompts show up in the **lead** session. You don't need to approve a teammate's plan.
- `SendMessage` can't answer a permission prompt for you. In auto mode, relayed approval claims are treated as untrusted and messages are reviewed before delivery. Blocked messages aren't delivered.
- **To cut prompts:** pre-approve common operations in permission settings *before* spawning.

## 8. Context, communication, storage

- Each teammate loads the same project context as a normal session: CLAUDE.md, MCP servers, skills.
- It gets the **spawn prompt only**. The lead's conversation history does **not** carry over.
- A stopped teammate notifies the lead with its final answer. An API-error stop includes the error text.
- Messaging is to one teammate by name. To reach everyone, send one message per recipient.
- Mailboxes: `~/.claude/teams/{team-name}/inboxes/{agent-name}.json`.
- Team config: `~/.claude/teams/{team-name}/config.json`. It holds runtime state. **Never edit by hand.**
- Tasks: `~/.claude/tasks/{team-name}/`. They persist after the session. Retention follows `cleanupPeriodDays`.
- Team name = `session-` + the first 8 characters of the session ID.

## 9. Best practices

1. **Give teammates full context in the spawn prompt.** They don't inherit the lead's history. Include paths, stack, focus areas and the output format you want.
   ```text
   Spawn a security reviewer teammate with the prompt: "Review the authentication module
   at src/auth/ for security vulnerabilities. Focus on token handling, session
   management, and input validation. The app uses JWT tokens stored in
   httpOnly cookies. Report any issues with severity ratings."
   ```
2. **Team size: start with 3–5.** Cost scales linearly, coordination overhead grows, and returns diminish. Three focused teammates often beat five scattered ones. With 15 independent tasks, start with 3.
3. **Size tasks well.** Too small means overhead beats benefit. Too large means long stretches without check-ins. Aim for self-contained units with a clear deliverable (a function, a test file, a review). **5–6 tasks per teammate** keeps everyone busy and lets the lead reassign.
4. **Start with research and review** (PR review, library research, bug investigation) before parallel code writing.
5. **Avoid file conflicts.** Two teammates editing one file overwrite each other. Give each a distinct set of files.
6. **Tell the lead to wait.** "Wait for your teammates to complete their tasks before proceeding." The lead sometimes starts doing the work itself or finishes early.
7. **Monitor and steer.** Check progress, redirect weak approaches, and synthesise findings as they arrive. Don't leave a team unattended for long.
8. **Use hooks** (`TeammateIdle`, `TaskCreated`, `TaskCompleted`) for quality gates.
9. **Prefer a single session** for routine or sequential work.
10. **Cost:** an in-process teammate's prompt cache lasts 5 minutes by default. Set `subagentPromptCacheTtl` to `1h` to keep it for an hour. The API bills 1-hour cache writes at a higher rate.

### Prompt patterns from the docs

**Parallel review**
```text
Spawn three teammates to review PR #142:
- One focused on security implications
- One checking performance impact
- One validating test coverage
Have them each review and report findings.
```

**Competing hypotheses**
```text
Users report the app exits after one message instead of staying connected.
Spawn 5 agent teammates to investigate different hypotheses. Have them talk to
each other to try to disprove each other's theories, like a scientific
debate. Update the findings doc with whatever consensus emerges.
```

## 10. Troubleshooting

| Problem | Fix |
|---|---|
| Teammates not appearing | In-process: check the agent panel below the prompt. The row may be hidden while idle, so message it by name. Check the task was complex enough to warrant a team. For split panes, run `which tmux`, or verify `it2` and the iTerm2 Python API. |
| Claude spawns teammates when you wanted subagents | Set `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` to `"0"`. |
| Too many permission prompts | Pre-approve common operations in permission settings before spawning. |
| Agent stopped early | Select it and give more instructions, or spawn a replacement. The lead may also stop early, so tell it to keep going. A message wakes an in-process teammate waiting to retry a failed API request. |
| Task stuck, dependents blocked | Teammates sometimes don't mark tasks complete. Update the status manually or ask the lead to nudge. |
| Teammates gone after `/resume` or `/rewind` | Expected. Tell the lead to spawn new ones. |
| Orphaned tmux session | See below. |

### Cleaning up an orphaned tmux session
Inside tmux: close the teammate panes in your own window. Outside tmux, the panes live in a `claude-swarm` session on a separate tmux server:

```bash
ls "${TMUX_TMPDIR:-/tmp}/tmux-$(id -u)/"          # find sockets named claude-swarm-<lead-pid>
ps -p <lead-pid>                                   # continue ONLY if this prints just a header line
tmux -L claude-swarm-<lead-pid> kill-session -t claude-swarm
```
`no server running` means the session has already ended.

## 11. Known limitations

- **No session resumption** for in-process teammates (`/resume`, `/rewind`).
- **Task status can lag**, which blocks dependents.
- **Slow shutdown:** teammates finish their current request first.
- **One team per session.** No extra named teams and no sharing across sessions.
- **No nested teams:** teammates can't spawn teammates.
- **No background subagents from in-process teammates.** Subagents run in the foreground. A definition with `background: true`, or `run_in_background: true`, errors.
- **Lead is fixed:** you can't promote a teammate or transfer leadership.
- **No per-teammate permission modes at spawn.**
- **Split panes need tmux or iTerm2.**

## 12. Checklist before creating a team

- [ ] Is a team really needed, or would one session or subagents do?
- [ ] Is the work splittable into independent pieces with **no shared files**?
- [ ] 3–5 teammates, roughly 5–6 right-sized tasks each.
- [ ] Each spawn prompt has full context (paths, goal, constraints, output format). Names are specified.
- [ ] Model chosen per teammate (in the prompt or the definition).
- [ ] Permissions pre-approved. Lead mode checked, because teammates inherit it.
- [ ] Reusable roles live in `.claude/agents/`, with the folder trusted.
- [ ] Lead told to wait for teammates and to synthesise.
- [ ] Hooks set up if quality gates are needed.
- [ ] Shut down teammates when done. Clean up orphaned tmux sessions.

## Related docs
- Subagents: https://code.claude.com/docs/en/sub-agents.md
- Cross-session messaging: https://code.claude.com/docs/en/cross-session-messaging.md
- Git worktrees (manual parallel sessions): https://code.claude.com/docs/en/worktrees.md
- Hooks: https://code.claude.com/docs/en/hooks
