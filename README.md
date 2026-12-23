# Agency

Plan for running a marketing agency with AI agent teams, where people approve the work.

- `index.html`: the plan, with a clickable dashboard mock-up. Download it and open it in a browser. All clients and numbers in the mock-up are sample data.
- `team.txt`: the 27 agents the plan uses, for the [agency-agents](https://github.com/msitarzewski/agency-agents) installer.

## Install the agents

Copy `team.txt` into a clone of agency-agents, then run this from that folder:

```bash
./scripts/install.sh --tool claude-code --agents-file team.txt
```

17 of the 27 agents set no tool limits. Restrict them before connecting any client accounts.

The plan also uses [Agent-Reach](https://github.com/Panniantong/Agent-Reach) for research and [Sellbird](https://github.com/ethanplusai/sellbird) for outreach.
