# agent-router

[Русская версия](README.ru.md)

A skill for Claude Code (also usable from Codex and Antigravity) that turns the
agent into an orchestrator for long, complex tasks. It splits the work into
subtasks, hands each one to the cheapest agent that can do it, runs them in
parallel waves, checks the results and merges them.

- **Any models.** The skill knows tiers (T1 cheap … T5 frontier), not models.
  Which agents and models you have, what they cost and what each is good at
  goes into your own table, `~/.config/agent-router/models.md`.
- **Mixed agents.** Claude subagents through the Agent tool, plus external CLI
  agents: Codex, Antigravity `agy`, OpenCode. They run headless, or visibly in
  [Herdr](https://herdr.dev), where you can watch and steer them.
- **Budgets.** Each subtask has a weight, each subscription a budget per task;
  the plan is re-cut onto cheaper rows before it overspends.
- **Small context.** The orchestrator reads only short summaries; briefs and
  full reports live in files.
- **Sandbox.** Every external agent runs in a `bwrap` jail: it writes only to its
  project folder, its temp folder and the run folder; `$HOME`, `~/.ssh`, `gh`,
  ssh-agent and docker are out of reach.

## Requirements

- Linux with [bubblewrap](https://github.com/containers/bubblewrap) (`bwrap`)
  and Python 3.11+, for external agents. Claude subagents alone need neither.
- The agent CLIs you want to use: `claude`, `codex`, `agy`, `opencode`.
- Optional: [herdr-core](https://herdr.dev) (`hc`) and the Herdr app, to see
  the agents work; `jq`.

## Installation

```bash
git clone https://github.com/vmpartner/agent-router.git ~/.claude/skills/agent-router
mkdir -p ~/.config/agent-router
cp ~/.claude/skills/agent-router/models.example.md ~/.config/agent-router/models.md
```

Edit `~/.config/agent-router/models.md`: your subscriptions with a budget per
task, and one row per model and effort with a tier, a weight and what it's good
at. Then check the CLIs (no model is called):

```bash
python3 ~/.claude/skills/agent-router/scripts/agents.py doctor
```

Codex and Antigravity read the same folder:

```bash
ln -s ~/.claude/skills/agent-router ~/.codex/skills/agent-router
ln -s ~/.claude/skills/agent-router ~/.gemini/skills/agent-router
```

### Herdr templates (optional)

`templates/` has one template per agent, on the CLI's default model. Install
them (this overwrites templates of the same name):

```bash
mkdir -p ~/.config/herdr-core/templates
for f in ~/.claude/skills/agent-router/templates/*.md; do
  sed "s|{{HOME}}|$HOME|g" "$f" > ~/.config/herdr-core/templates/$(basename "$f")
done
```

For another row of your table, copy a template under a new name, add
`--model`/`--effort` to its `command`, and put the name in the row's Template
column.

### Cleanup timer (optional)

Finished children stay in `hc` so you can read their work. A systemd timer
removes those finished or idle for more than 12 hours:

```bash
mkdir -p ~/.config/systemd/user
ln -s ~/.claude/skills/agent-router/systemd/hc-gc.* ~/.config/systemd/user/
systemctl --user daemon-reload && systemctl --user enable --now hc-gc.timer
```

`python3 ~/.claude/skills/agent-router/scripts/agents.py gc --dry-run` shows
what it would remove.

## Usage

Ask for it in Claude Code: "use agent-router: …", "split this between
agents", "get a second opinion from codex". The router writes its plan, briefs
and reports into a new `/var/tmp/agent-router-*` folder and ends with a table
of who ran, at what weight, and a list of files you may delete.

Headless run of one agent, outside the skill:

```bash
python3 ~/.claude/skills/agent-router/scripts/agents.py run --agent codex \
  --cwd ~/src/project --prompt-file brief.md --mode analyze
```

## Checking the sandbox

```bash
python3 ~/.claude/skills/agent-router/scripts/test_jail.py
```

Runs probes inside a real `bwrap` (writes, git, `$HOME`, sockets, `hc`). It
needs a running `hc`.

## See also

- [AirHerdr](https://github.com/vmpartner/airherdr): a GoLand plugin that shows
  `hc` agents in the IDE. Agents the router starts in `hc` appear as a
  sub-agent tree under your session, each one opens as an editor tab.
  Install it from
  [JetBrains Marketplace](https://plugins.jetbrains.com/plugin/36536-airherdr).

## License

[MIT](LICENSE)
