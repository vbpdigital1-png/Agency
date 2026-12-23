# Plan: dashboard

## Goal

One private page with Home, Projects and Teams, built only from your real files. Done when every item matches its file and you have opened it on your computer.

## Approach

**A snapshot page.** A small Python script reads the project files and makes one file, `dashboard.html`, which you open in your browser. The Orchestrator remakes it after each status change. The top says "Snapshot made at…". It does not update itself: you open the newest copy.

**Why not a small local server?** It would update live, but in a cloud session it runs on a temporary machine your browser may not reach, and stops when the session ends. A page file works either way. We can add a server later if you work on your own computer.

**Approve buttons: not in version 1.** A page file cannot reach the Orchestrator, so "Approved" would be untrue. Each "Needs you" item gets a **Copy my reply** button instead. It says: "Nothing is approved until you paste this into the chat."

**Busy teams.** The Orchestrator notes each agent's start and removes the note when it finishes. The page says "Marked working at 14:05", never "live". After one hour it says "Not confirmed since 14:05". With no note, it says "No work recorded". Teams not set up show "Next" or "Later".

**Progress** shows the stage, such as "Stage 3 of 6", not an invented percentage.

## STATUS.md format

Only the Orchestrator writes this file.

```
# Dashboard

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

- Keep every heading, in this order. Empty lists contain `- none`.
- Stage: Idea, Research, Plan, Build, Test or Launch.
- State: Active, Paused or Finished.
- Working: start time, team name from `docs/teams.md`, agent file name, task.
- One line per item, newest first. No `|` inside the text.
- Times are UTC, from the computer's clock, never guessed.

If a file breaks these rules, the page shows "Cannot read this status" and why. It never guesses or hides the project.

**Instructions to change:**

- `projects/README.md`: add this format.
- `CLAUDE.md`: point to the format; add and remove Working lines around each agent; remake the page after each status change.
- `docs/teams.md`: say version 1 has three screens, and that the table's columns must not change because the page reads them.
- `.gitignore`: leave out `dashboard.html`, as the repository may be public.
- This project's `STATUS.md`: convert it.

Agent files need no change: they only read STATUS.md.

## Not included

Ideas and Money screens, live updates, logins, hosting, and opening project files from the page (it lists their names).

## Steps

1. **Set the format** (Orchestrator). Result: the five changes above. Check: this project's STATUS.md follows every rule.
2. **Design** (`ui-designer`). Result: `design.html`, all three screens using this project's real details. Check: you open it on your computer and approve the look.
3. **Build** (`frontend-developer`). Result: `build.py`, which makes `dashboard.html`. Check: one command makes the page, with all 14 teams and every project.
4. **Test** (`evidence-collector`). Result: a report with screenshots. Check: items match the files; copies with a broken status, missing status, old Working line and very long text show correctly; the copy button works.
5. **Verdict** (`reality-checker`). Result: ready or not. Check: every part of the goal has evidence, except you opening it.
6. **Deliver** (Orchestrator). Result: you have the page. Check: you open it and it matches the files.

## Risks

- **You may not be able to open a file from a cloud session.** Not tested yet. Step 2 finds out before we build. If it fails, we stop and offer choices.
- **The Orchestrator forgets an update.** Each project shows its "Updated" time, so old information is visible.
- **Cloud work disappears** unless saved to GitHub. The Orchestrator offers this regularly.

## Needs your OK

- This plan, including the changes to shared files.
- Each save to GitHub, asked separately.

No costs or logins.

## Questions

None. I assumed cloud sessions; your own computer works too.
