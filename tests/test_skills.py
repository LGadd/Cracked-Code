"""Skills: what /skills switches on reaches the model once, and what is off costs nothing."""

import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from cracked_code import repl, safety, skills, tools


class Skills(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        root = Path(self._tmp.name)
        self.ws = root / "ws"
        env = mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": str(root / "config")})
        env.start()
        self.addCleanup(env.stop)
        for folder, name in ((root / "config" / "cracked" / "skills", "video"), (self.ws / ".cracked" / "skills", "deploy")):
            folder.mkdir(parents=True)
            (folder / f"{name}.md").write_text(f"how to {name}\n")
        self.msgs = [{"role": "system", "content": "SYSTEM"}]

    def tearDown(self):
        self._tmp.cleanup()

    def test_found_lists_global_then_workspace_and_all_start_off(self):
        self.assertEqual(list(skills.found(self.ws)), ["global:video", "workspace:deploy"])
        self.assertEqual(skills.enabled(self.ws), [])

    def test_make_dirs_creates_both_folders(self):
        ws = self.ws.parent / "new"
        with mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": str(ws / "cfg")}):
            skills.make_dirs(ws)
            self.assertTrue(all(d.is_dir() for d in skills.dirs(ws).values()))
            starters = ["global:add-skill", "global:crack-a-skill", "global:write-skill"]
            self.assertEqual(list(skills.found(ws)), starters)  # copied in with the folder, and off
            self.assertEqual(skills.enabled(ws), [])
            skills.found(ws)["global:add-skill"].unlink()
            skills.make_dirs(ws)  # again: no error, and a deleted starter skill stays deleted
            self.assertEqual(list(skills.found(ws)), starters[1:])

    def test_nothing_on_changes_nothing(self):
        skills.apply(self.msgs, self.ws)
        self.assertEqual(self.msgs, [{"role": "system", "content": "SYSTEM"}])

    def test_skills_go_at_the_end_of_the_system_prompt(self):
        skills.save(self.ws, ["global:video"])
        skills.apply(self.msgs, self.ws)
        self.assertEqual(self.msgs[0]["content"], "SYSTEM" + skills.HEAD + "\n## Skill: video (global)\nhow to video\n")
        skills.apply(self.msgs, self.ws)  # again: not added twice
        self.assertEqual(self.msgs[0]["content"].count("how to video"), 1)

    def test_mid_session_changes_reach_the_system_prompt_too(self):
        self.msgs += [{"role": "user", "content": "one"}, {"role": "assistant", "content": "done"}]
        skills.save(self.ws, ["global:video", "workspace:deploy"])
        skills.apply(self.msgs, self.ws)
        self.assertIn("## Skill: deploy (workspace)\nhow to deploy", self.msgs[0]["content"])
        skills.save(self.ws, ["workspace:deploy"])
        skills.apply(self.msgs, self.ws)
        self.assertNotIn("video", self.msgs[0]["content"])
        skills.save(self.ws, [])
        skills.apply(self.msgs, self.ws)
        self.assertEqual(self.msgs[0]["content"], "SYSTEM")
        self.assertEqual(len(self.msgs), 3)

    def test_a_skill_whose_file_is_gone_is_skipped(self):
        skills.save(self.ws, ["global:video", "global:lost"])
        skills.apply(self.msgs, self.ws)
        self.assertNotIn("lost", self.msgs[0]["content"])
        self.assertEqual(skills.summary(self.ws), "lost (file is gone), video (~3 tok)")

    def test_command_switches_by_name_and_keeps_it_for_the_folder(self):
        ctx = tools.Ctx(workspace=self.ws, guard=safety.Guard(self.ws))
        args = SimpleNamespace(context=1000, compact_at=0.5, max_turns=-1, base_url="http://127.0.0.1:9/v1")
        r = repl.Repl(args, {"vision": "auto"}, ctx, SimpleNamespace(model="m"), self.msgs, None)
        said = []
        r.say = lambda text, rgb=None: said.append(text)
        r.cmd_skills("")
        self.assertEqual(said, ["Global", "  [ ] video  ~3 tok", "Workspace", "  [ ] deploy  ~3 tok", "/skills <name> switches one on or off"])
        r.cmd_skills("video")
        self.assertEqual(skills.enabled(self.ws), ["global:video"])
        self.assertEqual(said[-1], "skills on: video")
        self.assertEqual(r.skills_line(), "skills video ~3 tok\n")  # above the modes in the status bar
        self.assertTrue(r.status().startswith("skills video ~3 tok\n"))
        self.msgs.append({"role": "user", "content": "go"})
        r.cmd_skills("video")
        self.assertEqual(skills.enabled(self.ws), [])
        self.assertEqual(said[-2], "skills off: video")
        self.assertIn("re-reads this conversation once", said[-1])
        r.prompt = object()  # a colour terminal: the tick list, where x marked deploy and Enter twice confirmed
        with mock.patch("cracked_code.prompt.pick", return_value=({"global:video"}, {"workspace:deploy"}), create=True):
            r.cmd_skills("")
        self.assertEqual(list(skills.found(self.ws)), ["global:video"])
        self.assertEqual(said[-3:-1], ["skills on: video", "skills deleted: deploy"])
        r.cmd_skills("nope")
        self.assertIn("no skill named nope", said[-1])


if __name__ == "__main__":
    unittest.main()
