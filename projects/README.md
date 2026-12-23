# Projects

The Orchestrator makes one folder here for each project. If this repository is public, so is everything committed here.

Each folder holds `brief.md` (what the user asked for) and `STATUS.md` (where it stands).

## STATUS.md format

The dashboard reads this file, so follow it exactly. Only the Orchestrator writes it.

```
# Project name

Stage: Plan
State: Active
Updated: 2026-12-23 14:05 UTC
Next: Approve the plan

Working:
- 2026-12-23 14:05 UTC | Planner | planner | Writing the plan

Needs you:
- 2026-12-23 | Approve plan.md?

Done:
- 2026-12-23 | Brief written
```

- Keep every heading, in this order. An empty list contains `- none`.
- **Stage:** Idea, Research, Plan, Build, Test or Launch.
- **State:** Active, Paused or Finished.
- **Working:** start time, team name from `docs/teams.md`, agent file name, task.
- One line per item, newest first. No `|` inside the text.
- Times are UTC, from the computer's clock, never guessed.
