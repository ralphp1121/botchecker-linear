# Prioritisation rubric

Score each candidate issue 0–3 on each factor. Rank by total, then break ties with the rules below.

| Factor | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| **Customer impact** | Nobody asked | One internal wish | Tester or support request | Several requests, or blocks a core scan |
| **Request count** | None | 1 | 2–3 | 4 or more linked customer requests |
| **Milestone fit** | Not in v1 scope | Nice for a later milestone | Supports the current milestone | Required for the current milestone |
| **Effort (devops)** | More than 1 day | Needs splitting | Fits 2–3 h | Under 1 h |
| **Risk (secops, inverted)** | High, large security work | Medium | Low | Reduces risk |
| **Unblocks others** | Nothing | One issue | Two or three issues | A whole milestone |

## Tie-breakers, in order
1. Security fixes for a shipped behaviour beat everything else.
2. Work on the critical path of the current milestone (see the BotCheck MVP milestones in Linear).
3. Smaller effort first.
4. Older request first.

## Hard filters
- **v1 out of scope** (accounts, scan history, scheduled scans, PDF export, bulk scans, Linear feedback widget): label "post-v1". Never rank above in-scope work.
- **Violates a scanner hard rule** (bypassing a challenge, private-network scanning, personal data in logs): reject, with a comment explaining why.
- **Unclear problem statement:** ask for the missing detail in a comment; do not rank until answered.

## Output rule
Every re-ranking needs a one-sentence reason in the Linear comment.
