#!/usr/bin/env python3
"""Tests for look.py, in a made-up home folder with stand-in gh, vercel, crontab, lsof and zsh. Run: python3 test_look.py"""
import os
import plistlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

LOOK = Path(__file__).resolve().parent / "look.py"
PASSWORD = "npg_TopSecret9"
TOOLS = {
    "gh": 'case "$*" in "api user"*) echo tester;; *"$GH_HAS"*) echo \'{"isArchived":false,"visibility":"PRIVATE"}\';; '
          '*) echo "${GH_SAYS:-GraphQL: Could not resolve to a Repository with the name}" >&2; exit 1;; esac',
    "vercel": 'case "$*" in whoami) echo tester;; *inspect*) echo \'{"reason": "\'${VERCEL_SAYS:-project_not_found}\'"}\'; exit 1;; '
              '*ls*) echo \'{"projects":[{"name":"tide-clock-desktop"},{"name":"other"}]}\';; esac',
    "crontab": 'echo "0 4 * * * $HOME/bin/other.sh"; echo "*/30 * * * * cd $HOME/Developer/Tide-Clock && ./sync.sh"',
    "lsof": "exit 1",
    "zsh": 'case "$*" in *" ls") echo "ls is /bin/ls";; *) echo "not found"; exit 1;; esac',
}


class Look(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = Path(self.tmp.name).resolve() / "home"
        for d in ("Developer/_archive", "Developer/_ideas", "Documents", "Library/LaunchAgents", ".config/zsh", ".claude/projects/-Users-tonycoon/memory", "bin"):
            (self.home / d).mkdir(parents=True)
        for name, body in TOOLS.items():
            (self.home / "bin" / name).write_text("#!/bin/sh\n" + body + "\n")
            (self.home / "bin" / name).chmod(0o755)
        self.env = {**os.environ, "HOME": str(self.home), "PATH": "%s/bin:%s" % (self.home, os.environ["PATH"]), "GH_HAS": "nothing-matches"}
        self.put(".gitconfig", "[user]\n\tname = T\n\temail = t@example.com\n")

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, rel, text):
        p = self.home / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)
        return p

    def git(self, where, *a):
        subprocess.run(["git", *a], cwd=self.home / where, env=self.env, check=True, capture_output=True)

    def look(self, *a, **env):
        r = subprocess.run([sys.executable, str(LOOK), *a], env={**self.env, **env}, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def row(self, text, label):
        rows, on = [], False
        for l in text.splitlines():
            on = l.startswith(label) or (on and l.startswith(" "))
            rows += [l] if on else []
        return "\n".join(rows)

    def project(self):
        self.put("Developer/Tide-Clock/game.py", "x\n")
        self.git("Developer/Tide-Clock", "init", "-q", "-b", "main")
        self.git("Developer/Tide-Clock", "add", "-A")
        self.git("Developer/Tide-Clock", "commit", "-qm", "one")

    def test_a_failed_check_is_never_called_free(self):
        t = self.look("sunrise", "Harbor-Map", "harbor-map", "hm", GH_SAYS="error connecting to api.github.com", VERCEL_SAYS="not_authorized")
        self.assertIn("could not check", self.row(t, "github"))
        self.assertIn("could not check", self.row(t, "vercel"))
        self.assertNotIn("free", self.row(t, "github") + self.row(t, "vercel"))

    def test_taken_names_are_found_whatever_their_case(self):
        self.put("Developer/harbor_map/README.md", "x")
        self.put("Developer/_ideas/harbor-map.md", "x")
        t = self.look("sunrise", "Harbor-Map", "harbor-map", "ls", GH_HAS="Harbor-Map")
        self.assertIn("TAKEN: ~/Developer/harbor_map", t)
        self.assertNotIn("TAKEN: ~/Developer/_ideas", t)                 # a parked note is background, not a clash
        self.assertIn("~/Developer/_ideas/harbor-map.md is a parked note", t)
        self.assertIn("TAKEN", self.row(t, "github"))
        self.assertIn("TAKEN: ls is /bin/ls", t)

    def test_only_blueprint_plans_are_offered_and_strangers_are_asked_about(self):
        self.put("Documents/harbor-map-plan.md", "# Harbor map: build plan (2026-12-03)\n")
        self.put("Documents/tips-plan.md", "# Tips: Build plan (2026-11-19, revised 2026-11-20)\n")
        self.put("Documents/spam-plan.md", "# Spam: findings and plan\n")
        plans = self.row(self.look("sunrise", "Harbor-Map", "harbor-map", "hm"), "plans")
        self.assertIn("docs/plans/2026-12-03-harbor-map.md  (named for this project)", plans)
        self.assertIn("docs/plans/2026-11-19-tips.md  (another name, ask", plans)
        self.assertNotIn("spam", plans)

    def test_unsaved_work_in_an_extra_checkout_is_found(self):
        self.project()
        self.git("Developer/Tide-Clock", "worktree", "add", "-q", "-b", "bezel", str(self.home / "Developer/tide-bezel"))
        self.put("Developer/tide-bezel/game.py", "changed\n")
        unsaved = self.row(self.look("sunset", "tide clock"), "UNSAVED")
        self.assertIn("~/Developer/tide-bezel: 1 uncommitted: game.py", unsaved)

    def test_commits_that_were_never_pushed_are_found_on_any_branch(self):
        self.project()
        subprocess.run(["git", "init", "-q", "--bare", str(self.home / "remote.git")], check=True)
        self.git("Developer/Tide-Clock", "remote", "add", "origin", str(self.home / "remote.git"))
        self.git("Developer/Tide-Clock", "push", "-q", "origin", "main")
        self.assertIn("nothing", self.row(self.look("sunset", "tide-clock"), "UNSAVED"))
        self.git("Developer/Tide-Clock", "switch", "-qc", "side")
        self.git("Developer/Tide-Clock", "commit", "-q", "--allow-empty", "-m", "only here")
        self.git("Developer/Tide-Clock", "switch", "-q", "main")
        self.assertIn("side: ", self.row(self.look("sunset", "tide-clock"), "UNSAVED"))

    def test_the_database_is_named_but_its_address_is_never_printed(self):
        self.project()
        url = "postgresql://owner:%s@ep-calm-1%s.aws.neon.tech/db"
        self.put("Developer/Tide-Clock/web/.env.local", 'POSTGRES_URL="%s"\nDATABASE_URL_UNPOOLED="%s"\n' % (url % (PASSWORD, "-pooler"), url % (PASSWORD, "")))
        t = self.look("sunset", "Tide Clock")
        self.assertIn("Neon, in ~/Developer/Tide-Clock/web/.env.local: direct address in DATABASE_URL_UNPOOLED", t)
        self.assertNotIn(PASSWORD, t)
        self.assertNotIn("ep-calm", t)

    def test_a_local_test_database_is_not_taken_for_the_real_one(self):
        self.project()
        self.put("Developer/Tide-Clock/.env", "POSTGRES_URL=postgresql://postgres:postgres@127.0.0.1:54322/postgres\n")
        self.put("Developer/Tide-Clock/package.json", '{"dependencies":{"@supabase/supabase-js":"2"}}')
        t = self.row(self.look("sunset", "tide clock"), "database")
        self.assertIn("a local test copy only", t)
        self.assertIn("isn't on this Mac", t)

    def test_schedules_shortcuts_and_a_site_under_another_name(self):
        self.project()
        with open(self.home / "Library/LaunchAgents/com.t.tide.plist", "wb") as f:
            plistlib.dump({"Label": "com.t.tide", "ProgramArguments": [str(self.home / "Developer/Tide-Clock/sync.sh")]}, f)
        self.put(".config/zsh/project-shortcuts.zsh", 'alias tide="cd ~/Developer/Tide-Clock"\nalias two="cd ~/Developer/Tide-Clock-Two"\n')
        t = self.look("sunset", "tideclock")
        self.assertIn("cron: */30", t)
        self.assertNotIn("other.sh", t)
        self.assertIn("launch job: com.t.tide", t)
        self.assertIn("cloud schedules: not visible from here", t)
        self.assertIn("alias tide=", t)
        self.assertNotIn("alias two=", t)
        self.assertIn("tide-clock-desktop  (by name only", t)


if __name__ == "__main__":
    unittest.main()
