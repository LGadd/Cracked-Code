"""Skills: .md files of instructions the user switches on with /skills, per workspace.

Global skills live in ~/.config/cracked/skills/, a project's in <workspace>/.cracked/skills/; the file name is
the skill's name. The ones switched on are listed in <workspace>/.cracked/skills.json, so a new skill is off.
A skill that is off costs nothing: the model is never told it exists.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from . import agent, config

# Starts the skills block at the end of the system prompt. apply() cuts the prompt here to rebuild the block.
HEAD = "\n# Skills the user switched on: follow each one where it fits the task\n"


def dirs(ws: Path) -> dict[str, Path]:
    return {"global": config.path().parent / "skills", "workspace": ws / ".cracked" / "skills"}


STARTER = Path(__file__).parent / "starter_skills"  # add-skill, write-skill, crack-a-skill: shipped in the package


def make_dirs(ws: Path) -> None:
    """Both skills folders exist from the first start, so there is somewhere obvious to drop a skill.
    The first time the global one is made, the starter skills are copied into it: off, like any new skill.
    Only then, so a starter skill the user deleted or edited is never put back."""
    for scope, d in dirs(ws).items():
        try:
            first = not d.exists()
            d.mkdir(parents=True, exist_ok=True)
            if first and scope == "global":
                for f in STARTER.glob("*.md"):
                    shutil.copyfile(f, d / f.name)
        except OSError:  # a read-only home or workspace: skills are optional
            pass


def found(ws: Path) -> dict[str, Path]:
    """Every installed skill, global ones first: {"global:name": file, "workspace:name": file}."""
    return {f"{scope}:{p.stem}": p for scope, d in dirs(ws).items() for p in sorted(d.glob("*.md"))}


def enabled(ws: Path) -> list[str]:
    try:
        return [k for k in json.loads((ws / ".cracked" / "skills.json").read_text(encoding="utf-8")) if isinstance(k, str)]
    except (OSError, ValueError, TypeError):
        return []


def save(ws: Path, keys) -> None:
    f = ws / ".cracked" / "skills.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(sorted(keys)), encoding="utf-8")


def _section(key: str, file: Path) -> str:
    scope, _, name = key.partition(":")
    body = file.read_text(errors="replace", encoding="utf-8").strip()
    if len(body) > agent.INSTRUCTIONS_MAX:
        body = body[:agent.INSTRUCTIONS_MAX] + f"\n[cut: {file.name} is over {agent.INSTRUCTIONS_MAX} chars]"
    return f"\n## Skill: {name} ({scope})\n{body}\n"


def apply(messages: list[dict], ws: Path) -> None:
    """Make the end of the system prompt hold exactly the skills that are on. Called as each prompt is sent.

    Changing the system prompt mid-conversation makes the server re-read the whole history once, so that is the
    price of switching a skill (or editing its file) mid-session. Nothing on and none there: nothing is touched."""
    on, system = enabled(ws), messages[0]["content"]
    if not on and HEAD not in system:
        return
    have = found(ws) if on else {}
    block = "".join(_section(k, have[k]) for k in on if k in have)
    messages[0]["content"] = system.split(HEAD)[0] + (HEAD + block if block else "")


def size(file: Path) -> str:
    """A skill's rough cost, e.g. "~1.2k tok" (4 bytes a token)."""
    n = min(file.stat().st_size, agent.INSTRUCTIONS_MAX) // 4
    return f"~{n / 1000:.1f}k tok" if n >= 1000 else f"~{n} tok"


def costs(ws: Path) -> list[tuple[str, str]]:
    """The skills that are on, each with its rough cost: [("js-video", "~1.2k tok"), ("old", "file is gone")]."""
    have = found(ws)
    return [(k.partition(":")[2], size(have[k]) if k in have else "file is gone") for k in enabled(ws)]


def summary(ws: Path) -> str:
    """The skills that are on, for the startup line: "js-video (~1.2k tok), deploy (~300 tok)". None on: ""."""
    return ", ".join(f"{name} ({cost})" for name, cost in costs(ws))
