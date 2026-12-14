# ai-dev-team

Shell and Python glue that runs a small team of [Claude Code](https://docs.anthropic.com/en/docs/claude-code) agents on one Linux server (and, if you have one, a second machine).

I use this every day. An orchestrator agent splits work into tasks, each project agent (web, QA, research, content) works in its own tmux window, and anything that leaves the system (a deploy, a message, a post) waits until I approve it in Telegram.

This repo is a cleaned-up version of my setup: the same ideas and scripts, with my servers, chats and clients taken out.

## How it fits together

```mermaid
flowchart LR
    H([Me, in Telegram]) -- task --> O[Orchestrator<br/>Claude Code]
    O -- "bin/dispatch web '…'" --> T[(tasks/*.md)]
    T --> W[web agent<br/>tmux window]
    T --> Q[qa agent]
    T --> R[research agent]
    T -. "WORKER_HOST reachable" .-> L[agents on a<br/>second machine]
    W -- "approval new --type deploy_site" --> A[(approvals/pending)]
    Q -- "qa/&lt;site&gt;.pass" --> A
    A -- "Approve / Reject buttons" --> H
    H -- tap --> B[approval-bot] --> A
    A -- "approved + QA pass" --> D[deploy]
    C[cron: daily-run] -- "claude -p, headless" --> W & Q & R
    C -- summary --> H
```

## The pieces

| Script | What it does |
|---|---|
| `bin/launch` | Starts the tmux session. Only the orchestrator starts; agent windows get their command pre-typed, so a 2-core / 4 GB box runs just the sessions it needs. |
| `bin/dispatch <agent> "<task>"` | Writes the task to `tasks/<time>-<agent>.md`, starts the agent's Claude if needed and types the task into it. Refuses to start a new session when RAM or disk is low. |
| `bin/tmux-send` | Types into a Claude pane and presses Enter until the prompt is empty. A busy Claude swallows Enter now and then, and a lost task is worse than a slow one. |
| `bin/remote-dispatch` | Same as dispatch, on a second machine over SSH (I use a laptop on Tailscale). Copies the project there, never mirrors, so unsynced work is not deleted. |
| `bin/merge-task`, `bin/push-back` | Task files get lines appended on both machines. They are merged line by line before any copy, after a plain `rsync --update` once wiped a follow-up instruction. |
| `bin/approval` | The approval queue. Agents queue actions with a whitelisted type; nothing from an item is run as a shell string. A deploy only runs if QA left a `.pass` file for that build. |
| `bin/approval-bot` | Long-polls Telegram and turns button taps into `approval approve|reject`. Only the configured chat is obeyed. |
| `bin/daily-run` | Cron loop: each role runs headless (`claude -p`) with a time limit and a lock, and sends me a 5-line summary. |
| `bin/agent-exit` | Closes an agent's session to free memory (`/exit`, then SIGTERM if it hangs). |
| `bin/retro` | Reads an agent's last session log and lists failed tool calls, blocked actions and commands it repeated 3+ times. Repeated mistakes become rules in that agent's `CLAUDE.md`. |

Each agent is just a folder with a `CLAUDE.md` (its rules) and a `MEMORY.md` (what it did). See `examples/agents/web/CLAUDE.md`.

## Rules that came from real mistakes

- **Outward actions always go through approval.** An agent can write code all day; it cannot deploy, post or message anyone on its own.
- **QA gates deploys.** `deploy_site` checks for `qa/<site>.pass` before it runs anything.
- **Tasks live in files, not in shell arguments.** No quoting bugs, and every task has a record with its `DONE:` line.
- **Check disk before writing.** A full disk once truncated a JSON file mid-write. Now the loop skips the run under 800 MB free, and data is written to a temp file and moved into place.
- **Retro, then rules.** `bin/retro` finds the mistakes; only ones that repeat become rules, so `CLAUDE.md` files stay short.

## Setup

```bash
git clone https://github.com/HikeGrig/ai-dev-team ~/ai-dev-team
mkdir -p ~/.config/ai-dev-team && cp ~/ai-dev-team/.env.example ~/.config/ai-dev-team/env   # fill in the bot token and chat id
$EDITOR ~/ai-dev-team/agents.conf                                                       # your agents, folders and models
~/ai-dev-team/bin/launch
~/ai-dev-team/bin/dispatch web "Fix the mobile menu on the bakery site, then hand it to QA"
```

Needs bash, tmux, rsync, Python 3 and the `claude` CLI. The bot is optional: without it you approve with `bin/approval approve <id>`.

## License

MIT
