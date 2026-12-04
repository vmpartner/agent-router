# agent-router

[Русская версия](README.ru.md)

A skill for **Claude Code** (also works from **Codex** and **Antigravity
(`agy`)**) that turns your agent into an orchestrator for long, complex tasks.

Instead of burning a frontier model's quota and filling its context window with
routine work, the orchestrator splits the task into subtasks, hands each one to
the cheapest agent that can handle it (**Claude** subagents, **Codex**,
**Antigravity (`agy`)**, or **OpenCode**), runs them in parallel waves, checks
the results, and merges everything together.

## Why use it — examples

- **Big feature: the strong model plans, cheaper models dig and code.**
  Say: *"use agent-router: add CSV report export, write tests, and update the
  docs."* Instead of an expensive model reading dozens of files and spending
  quota on boilerplate edits, the orchestrator sends a cheap agent (`T1`) to
  scout the repo, writes a plan, and launches a parallel wave of executors (in
  separate `git worktree` checkouts when editing code in parallel). At the end,
  it runs verification and gives you a clean summary.
- **A second opinion from another model in one sentence.**
  Before merging an important PR or locking in an architecture decision, say:
  *"get a second opinion from codex"* or *"ask every agent what they think of
  this plan."* The router writes a short brief, runs Codex, `agy`, or OpenCode
  in read-only mode, and brings back a comparison of where different vendors'
  models agree and where they disagree.
- **Saves both quota and context.**
  The orchestrator doesn't read walls of code or full reports — briefs and
  detailed reports stay in files (`/var/tmp/agent-router-*`), and the main
  session reads only short summaries (up to 15 lines). Context stays lean even
  on long multi-step tasks, and at the end you get a table of who ran, at what
  weight, and which temp files you can delete.

## How it works

- **Model-agnostic by design.** The skill thinks in tiers (`T1` cheap and fast
  … `T5` frontier), not hardcoded models. Which agents and models you have,
  their relative weight, and their strengths live in your own table at
  `~/.config/agent-router/models.md`.
- **Budgets and smart escalation.** Each subscription has a weight budget per
  task. If a plan overspends, the router re-cuts it onto cheaper rows. If an
  executor fails, it checks why — fixing the brief or stepping up one tier
  (`T1 → T2 → T3`) instead of retrying the same model blindly.
- **Sandboxed external agents.** Every external CLI (Codex, `agy`, OpenCode)
  runs in a `bwrap` jail: it can write only to the project folder, its own temp
  folder, and the run folder. `$HOME`, `~/.ssh`, `gh`, `ssh-agent`, and
  `docker` are hidden, and agents never delete files (exact paths go into a
  "To delete" list for you).
- **Agent-to-agent communication and control via `hc` (or headless).**
  Without `hc`, external agents run headless in the background. When started
  inside [herdr-core](https://herdr.dev) (`hc`), agents get live communication
  and shared controls: the orchestrator spawns child agents, tracks their
  status, sends messages, answers clarifying questions, and can interrupt them
  — and children can even call sub-agents of their own. With
  [Herdr](https://herdr.dev) or the
  [AirHerdr](https://github.com/vmpartner/airherdr) plugin for JetBrains IDEs,
  the whole hierarchy shows up as a live tree where you can jump into any
  session and steer it yourself.

## Requirements

- Linux with [bubblewrap](https://github.com/containers/bubblewrap) (`bwrap`)
  and Python 3.11+, for external agents. Claude subagents alone need neither.
- The agent CLIs you want to use: `claude`, `codex`, `agy`, `opencode`.
- Optional: [herdr-core](https://herdr.dev) (`hc`) and the Herdr app (or the
  [AirHerdr](https://github.com/vmpartner/airherdr) plugin), to see the agents
  work; `jq`.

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

- [AirHerdr](https://github.com/vmpartner/airherdr): a JetBrains IDE plugin
  that shows `hc` agents in the editor. Agents the router starts in `hc` appear
  as a sub-agent tree under your session, each one opens as an editor tab.
  Install it from
  [JetBrains Marketplace](https://plugins.jetbrains.com/plugin/36536-airherdr).

## License

[MIT](LICENSE)
