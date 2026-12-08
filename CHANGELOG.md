# Changelog

## 0.1.11 (2026-12-08)

- **Sub-agents (beta, off by default).** `/subagents on` (config `subagents`) lets the model send 1 to 4 helper
  agents at once with the new `spawn_agents` tool. Each helper has its own fresh context and 20 turns, then reports
  back. Off, the tool is not offered and the system prompt is unchanged, so it costs no tokens.
  - A plain question goes to a **read-only** helper.
  - In Fuck It Mode a task can name its files: that helper may write only those, no file goes to two helpers, a
    shell command that looks like a write is refused, and each report lists the files that changed.
  - Each helper is listed under the modes: running with its time, then done or failed. `/subagents clear` empties
    the list once they have all finished.
  - Limits are in `docs/gotchas.md`: writers are fenced by tool, not by a sandbox.
- **Plans: `PLAN DONE`.** A step can answer `PLAN DONE` when it, or an earlier step, already did every step left.
  The harness ticks the rest without a turn each. Their checks still run at the end, so a false claim is caught.
- **New setting `plan_step_turns`** (default 25, `-1` = no limit): the model round trips one plan step gets before
  it counts as stuck. It was a fixed 25.
- **Fix:** a plan step that hit that limit said `out of turns (max_turns=25)` even with `max_turns = -1`. It now
  says `out of turns (plan_step_turns=25)`.
- **Fix:** a plan check that exits 126 (it tried to run a data file, like `assets/x.png exists`) is dropped and
  the step counts as done. Before, it blocked a finished step until the plan paused.

## 0.1.10 (2026-11-30)

- **`crack-a-skill` names its result `cracked-<name>`**: cracking `frontend-design` saves `cracked-frontend-design`
  next to the original, which is kept. A skill whose name already starts with `cracked-` is not cracked again.
  This changes the starter skill file only. If your copy in `~/.config/cracked/skills/` is from 0.1.9, replace it
  with `cracked_code/starter_skills/crack-a-skill.md`.

## 0.1.9 (2026-11-30)

- **Skills.** A skill is a `.md` file of instructions: `~/.config/cracked/skills/<name>.md` (global, offered in
  every project) or `.cracked/skills/<name>.md` (workspace, that project only). Both folders are created at start.
- **`/skills`** lists them under Global and Workspace with each one's rough token size. Up/Down move, Space
  switches one on or off, Enter confirms. `x` marks a skill for deletion: Enter then lists what will be deleted and
  a second Enter removes the files. `/skills <name>` switches one without the list.
- **Off costs no tokens.** Every skill starts off and the model is never told an off skill exists. What you switch
  on is kept per folder, also for a global skill. With nothing on, the system prompt is unchanged from 0.1.8.
- **On:** the skill sits at the end of the system prompt, after `AGENTS.md` and `CRACKED.md`. Switching one
  mid-session changes the system prompt, so the model re-reads the conversation once; `/skills` says so.
- **A `skills` line above the modes** (startup banner and the bar under the prompt) names each skill that is on
  with its rough token cost.
- **Three starter skills** ship in the package (`cracked_code/starter_skills/`) and are copied into the global
  folder the first time it is made, all off: `add-skill` (add a skill from a link), `write-skill` (write a new
  skill, or one that repeats what the session did) and `crack-a-skill` (rewrite a skill into a low-token version).
  Each acts only when asked. One you delete is not put back.

## 0.1.8 (2026-11-30)

- **Instruction files: a global `AGENTS.md` and a project `CRACKED.md`, nothing else.** Rules for every project go
  in `~/.config/cracked/AGENTS.md`; rules for one project go in `CRACKED.md` in its root folder. If both exist, both
  are added to the system prompt, `AGENTS.md` first and `CRACKED.md` second, each under a heading that names the file.
- **Changed from 0.1.7:** the global file used to be `~/.config/cracked/CRACKED.md` (rename it to `AGENTS.md`), and
  an `AGENTS.md` in a project folder used to stand in for a missing `CRACKED.md` (it is no longer read: put the
  rules in `CRACKED.md`).

## 0.1.7 (2026-11-30)

- **`/incognito` keeps the conversation off the disk.** It used to turn the web tools off and nothing else. Now,
  while it is on, nothing about the conversation is written: no session log in `.cracked/sessions/`, no prompt
  history, no `plan.md`, and big tool output is cut to its head and tail instead of being saved to `.cracked/out/`
  (the model runs the command again with `grep`, `head` or `tail`). Web search and fetch stay off, and no Telegram
  pings are sent. Still written: the file snapshots `/undo` needs, files the model creates, and `/export`.
- **It is a mode like the others.** INCOGNITO shows next to LOCKED IN, ONE SHOT and AUTO CHECKLIST in the banner, the
  bar under the prompt and the live footer. `/incognito` takes `on` or `off` (or nothing, to switch), works mid-task,
  and is saved as `incognito` in the config: new sessions start in it until you turn it off. `cracked --incognito`
  starts one session in it without saving.
- **Turning it off does not save the incognito turns.** That conversation stays unsaved; `/clear` starts one that is
  saved again.
- **`/forget`** clears the prompt history, on disk and in the running session.

## 0.1.6 (2026-11-30)

- **Big folders: an edited file that has not changed is not snapshotted again.** Since 0.1.5 each edited file in a
  folder over `warn_mb` has its own backup, and every one was checked on each snapshotting turn (about 5 ms each:
  512 ms a turn with 100 edited files). Now only the files whose size or modified time changed are (0.2 ms when
  none did). Projects within `warn_mb` were never affected.

## 0.1.5 (2026-11-30)

- **Big folders start at once.** Starting in your home folder, or any folder over `warn_mb` (1 GB), used to ask
  `[y/N/s]` and then snapshot everything, or nothing. Now there is no question, and nothing is snapshotted until a
  tool is about to change it:
  - an edit (`write_file`, `edit_file`, `replace_def`, `delete_file`) backs up that one file;
  - a shell command that may write snapshots each folder it names, and the folder's own files where you started.
    Commands that only read (`cat`, `ls`, `grep`, `git log`…) snapshot nothing.

  `/undo` and `/diff` cover all of it. A project within `warn_mb` works as before: everything, every turn.
  The limit: in a big folder, a script that writes into a folder its command does not name is not undone.
- **`warn_mb` changed meaning**: it no longer asks a question, it is the size above which a folder is not snapshotted
  whole. `0` = no limit. The `s` answer (start without snapshots) is gone; `snapshot = false` still turns them off.
- **The first task in an empty folder can be undone.**

## 0.1.4 (2026-11-30)

Less wasted work. On the benchmark suite (Qwen3.8 on Strata, defaults, 3 runs) the median went from 348 s and 326k
tokens to **294 s and 192k**, 68/68 every run; task 05 no longer swings between 11 and 62 s.

- **Throwaway scripts go in `.cracked/tmp/`** (cleared after a day) instead of the project; a script is added to the
  project only when the task asks for the script itself, in `scripts/`. `__pycache__` goes to a temp folder
  (`PYTHONPYCACHEPREFIX`). The system prompt no longer mentions `CRACKED.md`, which the model used to create uninvited.
- **Auto checklist** can answer DONE when the work is already finished, plan steps can say "already done", and it
  stays off in ONE SHOT.
- **After a clean plan**, a 2-line report with no tools instead of a tool round that re-checked finished work.
- **`replace_def` adds** a function or method that isn't there yet, and the same code under a new name renames it in place.
- **Enter during a task queues the next task** instead of steering the running one. `+ step` still adds a plan step;
  Ctrl+C to correct a task.
- **GLM models think low by default** (`reasoning_effort` unset → `low`): GLM otherwise thinks at length, sometimes
  until `max_tokens`. Setting `reasoning_effort` overrides it.

## 0.1.3 (2026-11-29)

- **LOCKED IN is on by default.** On the benchmark suite it costs about 11% time and 39% tokens (348 s · 326k
  against 314 s · 234k, all 68/68), all on the long tasks; in real use on hard, long tasks it often finishes sooner,
  because the model forgets less and needs fewer corrections. `/lockedin off` or `locked_in = false` turns it off.
  The README benchmark now shows the new default.

## 0.1.2 (2026-11-28)

- **Images on Ollama and hosted APIs.** Images used to turn on only when the server's model list said so, which only
  Strata does: on Ollama and hosted APIs, vision models had no `see_image`, `@image` or `--image`. Now Cracked also
  asks Ollama's `/api/show` (local and ollama.com), and the new `vision` setting (`auto`, `on`, `off`) covers APIs
  that never say. `/model` checks again for the new model.

## 0.1.1 (2026-11-28)

- **Auto checklist is on by default.** On the benchmark suite it took the same median time as off, varied less
  between runs and used fewer tokens. `/autochecklist off` or `auto_checklist = false` turns it off.
- **Mode switches in the terminal:** `/lockedin`, `/oneshot` and `/autochecklist` (`on`, `off`, or alone to flip;
  also mid-task) apply at once and save to the config file. The banner and the bar under the prompt show all three
  as on or off; the live footer names the ones that are on.
- **Windows is supported in beta.** A clean install from GitHub on Windows 11 (Python 3.14, Git for Windows, Ollama
  with `glm-5.3-flash:cloud`) passed a write-run task, `cracked -c`, an edit-run task and `/undo`. The setup and its
  install steps are in `docs/windows.md`.

## 0.1.0 (2026-11-27)

The first public release: the terminal harness. The web dashboard follows in a later release.

- **Agent loop** with native tool calls: `read_file`, `write_file`, `edit_file` (one or several edits, all or none),
  `replace_def` (a Python function or class by name), `delete_file`, `run_shell`, `web_search`, `web_fetch`, plus
  `see_image` when the server lists image input for the model. A syntax check runs on `.py`, `.json` and `.js`
  writes.
- **Built for Qwen3.8 Flash-Next on Strata:** no config needed on Strata's default port (the model, window and image
  support are read from the server); an append-only history that keeps Strata's prompt cache; thinking capped per
  turn (`auto_think`); a reply that repeats itself is cut early. Other OpenAI-compatible servers work, best effort.
- **Safety:** approvals with the diff shown first, a deny-list for the unrecoverable, and git snapshots before every
  turn in a separate store (`/undo`, `/diff`). Three modes on Shift+Tab: manual, Fuck It, INVESTIGATE (read only).
- **Context:** large outputs spill to files, auto-compaction, finished tasks fold away once the history is large,
  `LOCKED IN` mode for long tasks.
- **Plans:** `/plan <goal>` researches and writes a plan, then runs it one step at a time; the model's own checklists
  (`todo_write`) and `auto_checklist` use the same runner.
- **Terminal:** a live status line, mid-task steering, a coloured answer with tables and syntax-coloured code,
  `/` and `@` menus, sessions (`cracked -c`, `/resume`), `/btw`, `/init`, `/jobs` with Ctrl+B to background a
  command, `theme = "light"`, and a 256-colour fallback.
- **Project rules** in `CRACKED.md` (or `AGENTS.md`), global rules in `~/.config/cracked/CRACKED.md`.
- **Telegram pings** (optional) when a task ends or a question waits.
- **Windows** support through Git Bash.
