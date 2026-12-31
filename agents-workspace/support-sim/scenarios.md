# Drill scenarios

One ticket, several possible causes, so the ticket alone does not give the answer.
Source: https://linear.app/docs/github.md (stored copy retrieved 2026-10-26; re-check before relying on it).

## Family `merge`: "I merged my fix but the issue never closed."
Branch name must not contain the issue ID.
| Variant | Planted cause |
|---|---|
| merge-ref | PR description uses `ref BOT-n` (non-closing word) |
| merge-relates | PR description uses `relates to BOT-n` (link only, no status change) |
| merge-second-pr | Two PRs close the issue and one is still open |

## Family `link`: "My pull request doesn't show on the issue."
| Variant | Planted cause |
|---|---|
| link-no-id | No issue ID in branch, title, description or commits |
| link-comment | `Fixes BOT-n` appears only in a PR comment |
| link-skip | Branch contains the ID, description says `skip BOT-n` |

## Later (not built)
Issue removed from the cycle · bug marked duplicate or canceled. Check the behaviour in Linear before adding.
