<p align="center"><img src="docs/logo.png" alt="CRACKED code" width="720"></p>

# Cracked Code

**Website: [cracked.gaddgames.co.uk](https://cracked.gaddgames.co.uk)**

A small, fast coding agent for the terminal, **built for Qwen3.8 Flash-Next on
[Strata](https://github.com/Niko1221/Strata)**, on Linux, with Windows in beta. Qwen3.8 on Strata is the only
model and server tuned and tested before a release; others work, best effort (see Requirements). Pure Python, two small dependencies (`prompt_toolkit` for the
prompt, `pygments` for code colours), native tool calling, about 1,100 tokens of fixed prompt.

On a local GPU every prompt token costs reading time, so Cracked keeps the prompt lean and the turns few. We ran the
same 11-task suite (68 checks) with four harnesses on three models, two local and one in the cloud, 3 runs each. Every
harness scored 68/68 in every run. Cracked was the fastest on every model, 1.9–3.4× faster, and used 3.3–11.5× fewer tokens:

| Harness (median of 3 runs) | Qwen3.8 Flash-Next IQ3_S (local) | Swift 1.5 IQ2_XS (local) | DeepSeek V4.1 Flash (cloud) |
|---|---|---|---|
| **Cracked Code** | **294 s** · 192k tok | **138 s** · 143k tok | **45 s** · 137k tok |
| Claude Code | 569 s · 1.03M tok | 375 s · 1.17M tok | 106 s · 1.16M tok |
| Pi | 666 s · 765k tok | 347 s · 620k tok | 122 s · 454k tok |
| Qwen Code | 763 s · 1.75M tok | 465 s · 1.64M tok | 116 s · 1.36M tok |

| Cracked is… | on Qwen3.8 IQ3_S | on Swift 1.5 | on DeepSeek |
|---|---|---|---|
| vs Claude Code | 1.94× faster · 5.4× fewer tokens | 2.71× faster · 8.2× fewer | 2.36× faster · 8.5× fewer |
| vs Pi | 2.27× faster · 4.0× fewer tokens | 2.51× faster · 4.3× fewer | 2.71× faster · 3.3× fewer |
| vs Qwen Code | 2.60× faster · 9.1× fewer tokens | 3.36× faster · 11.5× fewer | 2.56× faster · 9.9× fewer |

Against Pi, the lean harness, Cracked was faster on 10 of 11 tasks on Qwen3.8 (level on the other) and on all 11 on Swift and
DeepSeek, and used fewer tokens on every task on all three models.

How they were run:
- **Local:** one RTX 5070 Ti (16 GB), Strata with its DFlash2 drafter. Swift 1.5 is built on Qwen3.8 Flash-Next and runs at
  about twice the decode speed of IQ3_S, so every harness is quicker on it.
- **Versions:** Cracked v0.1.4 on Qwen3.8 and DeepSeek, v0.1.10 on Swift (default settings: LOCKED IN and auto checklist on,
  ONE SHOT off); Claude Code 2.1.332; Qwen Code 0.26.6; [Pi](https://github.com/badlogic/pi-mono) (pi-coding-agent 0.73.1),
  all with default settings. Everything auto-approved, as `cracked --yes`.
- **Dates:** Qwen3.8: Cracked 2026-11-29/30 (runs 315 · 294 · 270 s), Claude Code and Qwen Code 2026-11-30, Pi 2026-11-30.
  Swift: Cracked, Claude Code and Qwen Code 2026-11-30, Pi 2026-12-01. DeepSeek (via Ollama Cloud): Cracked, Claude Code and
  Qwen Code 2026-11-30, Pi 2026-12-01.
- On Qwen3.8, Cracked's runs used an older Strata engine (0.1.66) than some of the others' (0.1.70), which, if anything, favoured them.

The suite itself is not in this repo yet.

### LOCKED IN on vs off (Cracked Code only)

[LOCKED IN](#modes-for-long-and-quick-tasks) keeps every ask, failure and changed file through long tasks, and pays
for it in speed. It's on by default since v0.1.3. Same suite, Qwen3.8 on Strata, 2026-11-28, 3 runs each, ONE SHOT off and auto checklist on in both:

| LOCKED IN | Score | Time, median [range] | Tokens, median |
|---|---|---|---|
| **On** (the default) | 68/68 ×3 | **348 s** [314–447] | **326k** |
| Off | 68/68 ×3 | 314 s [301–336] | 234k |

On, it's about 11% slower with 39% more tokens, all of it on the long tasks, where the ledger is restated and the
history stays bigger; the short tasks take the same time either way. It's on by default because in our own use on
hard, long tasks it often finishes sooner overall: the model forgets less and needs fewer corrections. For quick
jobs, `/lockedin off` gives back the speed. These on/off runs are from v0.1.3; v0.1.4 cut the default (on) to 294 s · 192k
(see the table above).

Design stance: the harness has no opinion about what the model may work on. It has exactly one behavioural
rule, *don't wreck the work*, and three mechanical safeties so that damage is always recoverable.

## Requirements

- **Linux**, or **Windows 10/11 in beta** with Git for Windows (the model's shell commands run in Git Bash).
  Windows runs the offline tests in CI and has a tested setup with Ollama: [docs/windows.md](docs/windows.md).
  macOS may work but is untested and unsupported.
- Python 3.11 or newer.
- A server with an OpenAI-compatible `/v1/chat/completions` and native tool calls. **Tested:** Strata serving
  Qwen3.8 Flash-Next. **Best effort:** llama.cpp's `llama-server`, Ollama, LM Studio, vLLM and hosted APIs. These
  work by setting `base_url`, but they are not tuned or tested before a release, and a weak model fails at tool
  calls whatever the harness does.

## Install

```bash
pipx install cracked-code        # or: uv tool install cracked-code
```

Before it is on PyPI, or for a fixed version: `uv tool install git+https://github.com/LGadd/Cracked-Code.git@v0.1.11`.
Windows: see [docs/windows.md](docs/windows.md). From a checkout: `uv venv .venv && uv pip install --python .venv/bin/python -e .`, then `.venv/bin/cracked`.

## 60-second start

```bash
# 1. have Strata serving Qwen3.8 on its default port
curl -s http://127.0.0.1:8080/v1/models      # confirm it is up

# 2. run it: no config needed, the model, window and image support are read from Strata
cd /path/to/your/project
cracked                                       # REPL
cracked -p "add a --verbose flag to cli.py"   # one shot
cracked -c                                    # carry on with this folder's last session
cracked --show-config                         # every setting and where it came from
```

Settings, when you want them, live in `~/.config/cracked/config.toml`: see [docs/setup.md](docs/setup.md). For
another server:

```toml
base_url = "http://127.0.0.1:8081/v1"   # llama-server, Ollama (:11434), LM Studio (:1234) ...
model = "my-model"                      # only if the server serves several
api_key_env = "OPENROUTER_API_KEY"      # only for a hosted API: the env var that holds the key
```

## Safety: read this first

Cracked runs shell commands **on your machine, unsandboxed**. The model can do anything your user can do.

1. **Approvals:** reads never ask. In manual mode (the default), edits and overwrites ask, with the diff shown first.
   New files and appends don't ask. `delete_file` always asks, even in Fuck It Mode.
2. **Deny-list:** 9 regexes for the unrecoverable only (`rm -rf /`, `mkfs`, `dd of=/dev/…`, `reboot`, fork bomb, …).
   It is a seatbelt, **not a security boundary**: everything else runs.
3. **Git snapshots:** before every turn the workspace is committed to a separate repo in
   `~/.local/share/cracked/snapshots/`, so your own git history stays clean. `/undo` and `/diff` use it. Images,
   video, audio, `node_modules/` (`snapshot_skip`) and files over 20 MB (`snapshot_max_mb`) are left out, so they
   cannot be undone. In a folder over 1 GB (`warn_mb`: your home folder, a folder of projects) nothing is snapshotted
   until a tool is about to change it: an edit backs up that one file, and a shell command that may write
   snapshots the folders it names. A script that writes somewhere its command does not name is not undone there.

There is no refusal layer, no persona and no values in the prompt. Point it at a project folder, not your home
folder (it warns you), and use a VM or container for anything you can't afford to lose. `scripts/jail.sh` is the
bubblewrap jail the live tests use. [docs/gotchas.md](docs/gotchas.md) has the exact limits of each safety.

## Using it

Type a task at `>_`. While it runs, one spinner line says what the model is doing (reading, thinking, writing, or
which tool), and each finished tool call is one line. The answer comes under a neon bar, and a rule closes the task
with its time and the files changed. **Ctrl+O** shows full detail (reasoning, turns, diffs). **Esc** stops the
task. Type while it works and press Enter to queue your next task: it runs when this one finishes (Esc or Ctrl+C
to stop and correct a task instead).

**Shift+Tab** cycles the mode:
- **manual**: approvals ask
- **Fuck It**: everything auto-approved (deletes still ask)
- **INVESTIGATE**: read only. It reads, reports what it found, then stops.

`/help` lists everything. The ones you will use most:

| Command | What it does |
|---|---|
| `/undo` | the files back to before the last task, and the model forgets it |
| `/diff` | everything changed this session |
| `/plan <goal>` | research and write a plan (read-only), then run it step by step |
| `/btw <question>` | a side question answered from the conversation, not kept |
| `/init` | draft a `CRACKED.md` (project instructions) from the repo |
| `/skills` | switch skills on or off for this folder, or delete one (see [Skills](#skills)) |
| `/lockedin`, `/oneshot`, `/autochecklist` | switch the task modes below: `on`, `off`, or alone to flip it. Works mid-task too |
| `/subagents` | beta: let the model send up to 4 helper agents at once (see the modes below). `/subagents clear` empties their list |
| `/incognito` | a private conversation: nothing about it is written to disk, and web tools and Telegram pings are off (see the modes below) |
| `/forget` | clear the prompt history (the lines Up and Ctrl+R find, saved across sessions) |
| `/model` | list the server's models, or `/model <id>` to switch for this session |
| `/turns N` | most model round trips per task (-1 = no limit) |
| `/clear` | start a new conversation (the old one stays saved) |
| `/resume`, `/context`, `/copy`, `/export` | the last session, what fills the context, copy the last answer, save the chat as markdown |
| `!cmd` | your own shell command; the output is not sent to the model |
| `@path` | send a file with the task (Tab completes; `@pars` finds files anywhere) |

### Keys

| Key | What it does |
|---|---|
| **Enter** | send. End a line with `\` (or press **Alt+Enter**) for a new line; pasted text keeps its newlines |
| **Ctrl+X Ctrl+E** | write the task in `$EDITOR` |
| **Up/Down**, **Ctrl+R** | past tasks, and search them |
| **Ctrl+C** | clear the line |
| **Shift+Tab** | change mode, also mid-task |
| **Ctrl+O** | details: reasoning, every turn, diffs. Toggles, and replays the session in the other view |
| **Esc** | stop the task. The conversation is kept: type to carry on, or `/undo` |
| **Ctrl+B** | move a running shell command to the background (`/jobs` lists and kills them) |
| type + **Enter** mid-task | queue the next task; `+ something` adds a step to a running plan |

### Modes for long and quick tasks

Switch them with `/lockedin`, `/oneshot`, `/autochecklist` and `/incognito` (`on`, `off`, or alone to flip). The change applies
to the running session at once and is saved to `~/.config/cracked/config.toml`, so new sessions start the same way.
You can always see where they stand: the startup banner and the bar under the prompt show each one as **● ON** or
**○ off**, and while a task runs the footer names the ones that are on.

- **LOCKED IN** (`locked_in`, **on by default** since v0.1.3): for long tasks. Every ask (queued messages too), failed call and changed file
  is kept in a ledger that is restated every 10 turns and survives compaction, so nothing you asked for gets lost.
  A little slower, because the history stays bigger. Turning it on also turns the auto checklist on.
- **ONE SHOT** (`one_shot = true`): the model makes the change and stops, with no tests, builds or re-reads to
  confirm. You test it. The harness's own syntax check on `.py`, `.json` and `.js` writes still runs. Switching it
  mid-session changes the system prompt, so the next request reads the whole prompt once.
- **Auto checklist** (`auto_checklist`, **on by default**): a long task without a checklist (8 turns, or right after a
  compaction) gets one, and the harness walks the model through it step by step, like `/plan`.
- **INCOGNITO** (`incognito = true`, or `cracked --incognito` for one session): nothing about the conversation is
  written to disk. No session log (so `/resume` and `cracked -c` cannot bring it back), no prompt history, no plan
  file, and big tool output is cut instead of saved to `.cracked/out/`. Web search and fetch are off, and so are
  Telegram pings. Like the other modes it is saved, so new sessions start in it until you type `/incognito off`.
  Turning it off does not save the incognito turns: `/clear` starts a conversation that is saved again.
  Still written: the file snapshots `/undo` needs, the files the model creates, and `/export` when you ask for it.
- **SUBAGENTS** (`subagents = true`, **beta, off by default**, since v0.1.11): the model may send 1 to 4 helper agents at
  once, each with its own fresh context, and gets their reports back. A plain question goes to a read-only helper.
  In Fuck It Mode a task can name its files: that helper may write only those, and no file goes to two helpers.
  Each helper is listed under the modes as running, done or failed. Off, it costs no tokens.

### Images

With a vision model, attach an image with `@shot.png` in a task or `cracked --image shot.png -p "…"`, and the model
can open images itself with `see_image`. Images over the size cap are shrunk to 1024 px JPEG first (needs `ffmpeg`).

Cracked asks the server whether the model takes images: Strata and Ollama (local or ollama.com) say so, and images
turn on by themselves. Hosted APIs that don't say (NVIDIA's, for one) need `vision = "on"` in the config;
`vision = "off"` turns them off. `cracked --show-config` shows what it found.

### Context, kept small for you

- Throwaway scripts the model writes go in `.cracked/tmp/` (cleared after a day), not your project, and `__pycache__` goes to a temp folder.
- Tool output over 6,000 characters goes to a file; only a preview enters the context, and the model reads the rest if it needs it.
- The history is compacted automatically at 40% of the window (`compact_at`).
- Once the prompt passes 24,000 tokens, finished tasks fold down to the ask and the answer.
- **Loop check:** 4 failed calls in a row, the same call 3 times, or editing one file over and over makes the model
  stop and rethink. If it is still stuck, it asks you for a hint instead of burning turns.

### Command line

```bash
cracked                          # interactive, in the current folder
cracked -p "task"                # one task and exit; repeat -p to run several tasks in one session
cracked -c                       # carry on with this folder's last session (sessions save after every task)
cracked --yes                    # start in Fuck It Mode
cracked --incognito              # start in incognito: nothing about the conversation is written to disk
cracked --workspace ~/proj       # work in another folder
cracked --image shot.png -p "…"  # attach an image (repeatable)
cracked --max-turns 40           # stop and report after 40 model round trips
cracked --show-config            # every setting and where it came from
```

### Handy settings

All of them, with defaults, are in [docs/setup.md](docs/setup.md). The ones people change most:

| Key | Default | What it does |
|---|---|---|
| `theme` | `"dark"` | `"light"` for a light terminal background |
| `narrate` | `false` | one short "what I'm doing" line per turn, shown as `● …` |
| `bell` | `true` | ring the terminal bell when a task ends or an approval waits |
| `snapshot` | `true` | `false` turns snapshots off (no `/undo` or `/diff`) |
| `warn_mb` | `1024` | a bigger folder is not snapshotted whole, only the files edited and the folders shell commands name; 0 = no limit |
| `auto_think` | `true` | thinking at medium effort, capped per turn; `false` = the model's own default |
| `max_turns` | `-1` | model round trips per task; -1 = no limit |
| `plan_step_turns` | `25` | model round trips one plan step gets before it counts as stuck; -1 = no limit |

## Project instructions: CRACKED.md

`CRACKED.md` holds your standing instructions for one project, the same idea as a `CLAUDE.md` file. Put it in the
project's root folder. Cracked adds it to the system prompt at every start, so the model follows it in every
session without being told again.

- Instructions for every project go in a global file, `~/.config/cracked/AGENTS.md`. It is optional.
- Those are the only two files loaded. If both exist, both are added: the global `AGENTS.md` first, then the
  project's `CRACKED.md`, each under a heading that names the file. The project file comes last, so it wins where
  they disagree.
- An `AGENTS.md` inside a project folder is not read.
- `/init` drafts a `CRACKED.md` from your repo. Edits to the file take effect at the next start.
- Keep it short: it is sent with every request, and anything past 20,000 characters is cut. Write what the model
  cannot work out from the code (commands, conventions, things to leave alone), not what it can.

A template to start from:

```markdown
# Project: <name>

<One or two lines: what this project is and who uses it.>

## Commands
- Install: `<command>`
- Run: `<command>`
- Test: `<command>` (run this after every change)
- Lint / format: `<command>`

## Layout
- `src/`: <what lives here>
- `tests/`: <what lives here>

## Conventions
- <Language version, framework, style rules that are not obvious from the code>
- <Naming, error handling, how tests are written>

## Do not
- <Files or folders to leave alone, for example generated code or migrations>
- <Things that need asking first, for example adding a dependency or changing the public API>
```

## Skills

A skill is a `.md` file of instructions for one kind of task, sent to the model only while you have it switched on.

- **Global skills** live in `~/.config/cracked/skills/` and are offered in every project.
- **Workspace skills** live in `.cracked/skills/` inside a project and exist only there. `.cracked/` is
  git-ignored, so they are not committed with the project.

Cracked creates both folders when it starts. The file name is the skill's name.

**`/skills`** lists them under Global and Workspace, each with its rough size in tokens:

| Key | What it does |
|---|---|
| Up / Down | move |
| Space | switch the skill on or off |
| x | mark the skill for deletion (x again unmarks it) |
| Enter | confirm. If skills are marked for deletion it lists them first: Enter again deletes the files, Esc goes back |
| Esc | cancel, nothing changes |

`/skills <name>` switches one skill without the list.

- **Every skill starts off**, and what you switch on is kept for that folder only, also for a global skill.
- **Off costs nothing.** The model is never told an off skill exists, so no tokens are spent on it.
- **On:** the skill goes at the end of the system prompt, after `AGENTS.md` and `CRACKED.md`, as your next prompt
  is sent. A `skills` line above the modes names each skill that is on with its rough token cost.
- **Switching mid-session** changes the system prompt, so the model re-reads the conversation once with your next
  prompt (slow on a long one). Before the first prompt it is free.
- Anything in a skill past 20,000 characters is cut.

### Adding a skill

**By hand:** save the skill's `.md` file in one of the two folders, then switch it on with `/skills`.

```sh
curl -fsSL <raw url of the .md> -o ~/.config/cracked/skills/<name>.md   # global: offered in every project
curl -fsSL <raw url of the .md> -o .cracked/skills/<name>.md            # workspace: only this project
```

**By asking Cracked:** three starter skills do it for you. They are copied into `~/.config/cracked/skills/` the
first time Cracked starts, switched off like every skill, so they cost nothing until you switch one on with
`/skills`. Each one acts only when you ask for it. The originals are in
[`cracked_code/starter_skills/`](cracked_code/starter_skills): copy one from there if you deleted it.

| Skill | Switch it on, then say | What it does | Tokens while on |
|---|---|---|---|
| `add-skill` | `add this as a skill github.com/someone/their-skill` (global)<br>`add this skill github.com/someone/their-skill as a workspace skill` | Finds the raw file (GitHub, gists, other sites), saves it, and tells you about anything in it that runs commands or sends data. Global unless you say local, workspace or project | about 450 |
| `write-skill` | `write a global skill for making a release of a Python package`<br>`save what we just did as a workspace skill` | Writes a new skill, or one that repeats what the session just did. Asks global or workspace if you don't say. Never overwrites a skill | about 400 |
| `crack-a-skill` | `crack the js-video skill as a workspace skill`<br>`make a low-token global version of github.com/someone/their-skill` | Rewrites a skill, installed or from a link, to do the same job in fewer tokens: every command, path, warning and check stays. Asks global or workspace if you don't say. Saves it as `cracked-<name>` (`frontend-design` becomes `cracked-frontend-design`) and keeps the original. A skill already named `cracked-…`, under 2,000 characters, or one it cannot cut by a quarter, is left alone | about 500 |

Each new skill is left off for you to switch on. Switch the starter skill off again when you are done with it.

A skill is instructions the model will follow: read one from the internet before you switch it on.

## Tools

| Tool | What it does |
|---|---|
| `read_file` | read a text file, `offset`/`limit` lines |
| `write_file` | write a whole file, creates parent dirs |
| `edit_file` | replace one exact, unique occurrence, or a list of `edits` to one file (all or none) |
| `replace_def` | replace a Python function, method or class by name, without retyping the old code; adds it if it isn't there yet, and renames it in place when the new code has a new name |
| `delete_file` | delete one file: **always asks** |
| `run_shell` | run a command in the workspace: exit code + output, long output spills to a file |
| `see_image` | look at an image (offered only when images are on: see [Images](#images)) |
| `web_search` / `web_fetch` | DuckDuckGo search and URL fetch, no API keys |
| `spawn_agents` | send 1 to 4 helper agents at once (offered only when `/subagents` is on) |
| `todo_write` | the model's checklist for a task of 3 or more steps; the harness then walks it through one step at a time |

Anything else (git, compilers, curl, python) goes through `run_shell`, so the tool set stays small.

## Optional: Telegram pings

With `TG_TOKEN=...` and `TG_CHAT=...` in `~/.config/cracked-code/telegram.env`, Cracked messages you when a task
finishes (with the files changed) or a question has waited 15 s. No file, no messages. None in incognito either.

## Tests

```bash
python3 -m unittest discover -s tests -t .    # offline: no model or network needed
live-tests/run-all.sh                         # 7 live tests against a real model, in a bubblewrap jail
```

## Docs

- [docs/setup.md](docs/setup.md): every config key, env vars, the test jail
- [docs/gotchas.md](docs/gotchas.md): measured traps, read before you debug
- [docs/implemented.md](docs/implemented.md): how each part works, with the test evidence
- [docs/plan-mode.md](docs/plan-mode.md): the design of `/plan` and the checklist runner
- [docs/windows.md](docs/windows.md): Windows (beta): the tested setup, install steps, what differs
- [CHANGELOG.md](CHANGELOG.md) · [CONTRIBUTING.md](CONTRIBUTING.md)

The docs mention a web dashboard (a live view of the model, GPU and sessions, plus mode switches). It is not in this
release yet.

## License

MIT
