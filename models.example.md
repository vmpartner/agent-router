# Models

The agent-router skill reads this table before every plan. Copy it to
`~/.config/agent-router/models.md` and replace the rows with your own agents,
models and subscriptions. Keep it short: it is read every time.

## Budgets

Weight units each subscription may spend on one user task.

| Subscription | Budget per task | How to spend it |
|---|---|---|
| opencode (pay-per-use API) | unlimited | the default executor for any work |
| claude | 100 | thinking work and acceptance |
| codex | 20 | only rows that need codex's strengths |
| agy | 20 | only rows that need agy's strengths |

## Models

One row per model and effort. Weight: relative cost of one medium subtask
(20–30 minutes of agent work), comparable across rows. Template: the Herdr
template with this model and effort baked in (`hc templates`), or `—` to run
headless. Model `—`: the CLI's own default.

| Tier | Agent | Model | Effort | Weight | Template | Strengths |
|---|---|---|---|---|---|---|
| T1 | opencode | `provider/fast-model` | — | 1 | router-opencode | fast and cheap: lookups, extracts, bulk edits |
| T1 | claude | `haiku` | — | 1 | — | short simple subtasks in the Agent tool, `Explore` |
| T2 | claude | `sonnet` | medium | 3 | — | reading large volumes with conclusions, debugging, web search |
| T2 | codex | — | medium | 3 | router-codex | browser work, image generation |
| T3 | claude | `sonnet` | high | 5 | — | code across several modules |
| T3 | agy | — | high | 5 | router-agy | 1M context; second opinion from another vendor |
| T4 | claude | `opus` | high | 10 | — | plans, architecture, critical code, final acceptance, `Plan` |

## Notes

Anything the router should know about your setup: models not to use, quirks
of a provider, where to check the remaining quota.
