# My AI team

A personal team of AI agents that runs in Claude Code. You talk to the Orchestrator, it gives the work to the right agents, and it asks you before anything important happens.

## Start

Open this repository in Claude Code and say what you want, for example:

- "Build me a one-page site for my photography."
- "Compare the five best budgeting apps and tell me what people complain about."
- "This page is broken on my phone. Find out why and fix it."
- "What needs me?"

Each project gets its own folder in `projects/`.

## What's here

| File | What it does |
|---|---|
| `CLAUDE.md` | The Orchestrator: how it picks agents, and what it must ask you first |
| `.claude/agents/` | The 28 agents in the nine teams that are ready |
| `.claude/hooks/guard.py` | Asks you before risky actions, whatever an agent decides |
| `docs/teams.md` | All 14 teams, and which are ready |

## Your dashboard

`projects/dashboard/dashboard.html` shows what needs you, your projects and your teams. It is a snapshot, not live. The Orchestrator remakes it when something changes; just ask "Show me my dashboard". To make it yourself:

```bash
python3 projects/dashboard/build.py
```

The page itself is not saved to GitHub.

Projects, Trends, Outreach and Operations save what you type in your browser, not in this repository. Use Chrome or Edge, and press **Save a backup** now and then. Keep backups out of this repository, because they hold client details. To test those pages: `node projects/dashboard/test_pages.js`.

## The safety check

It asks before pushing, publishing, deleting, sending data, scanning a system, scheduling something, running an automation for real, opening password files, using Sellbird, or using a connected app for anything except reading. It needs Python 3; without it, those tools are blocked.

It is a strong safety net, not a perfect wall: a script can hide what it does. Don't connect bank or trading accounts to agents you leave unattended.

After changing it, run:

```bash
python3 tests/test_guard.py
```

## Optional: Agent-Reach

The Researcher works with normal web search. [Agent-Reach](https://github.com/Panniantong/Agent-Reach) adds YouTube transcripts, Reddit and more. Install it on your own computer, from that page only. Use a secondary account where it needs a login.
