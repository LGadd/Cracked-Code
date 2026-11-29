# Changelog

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
