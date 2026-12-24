"""Tests for review.py. Run: python3 plugins/double-dragon/assets/test_review.py

Fake reviewer commands stand in for agy and codex, so nothing leaves the machine. Every private
detail below is made up.
"""
import getpass
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "review.py")
GOOD = "MINOR · files/app.py:1 · rough edge\nRead: files/app.py, change.diff\nVERDICT: 0 BLOCKER, 0 MAJOR, 1 MINOR, 0 NIT"

# Stands in for agy: records how it was called, then plays the next canned reply.
FAKE_AGY = """#!%s
import json, os, sys
home = os.environ["FAKE_HOME"]
n = len([f for f in os.listdir(home) if f.startswith("call")])
json.dump({"argv": sys.argv[1:], "cwd": os.getcwd()}, open(os.path.join(home, "call%%d.json" %% n), "w"))
replies = json.load(open(os.path.join(home, "replies.json")))
print("ERROR: logging before google.Init: noise")
print(json.dumps({"status": "SUCCESS", "response": replies[min(n, len(replies) - 1)]}))
""" % sys.executable

FAKE_CODEX = """#!%s
import json, os, sys
home = os.environ["FAKE_HOME"]
json.dump({"argv": sys.argv[1:], "stdin": sys.stdin.read()}, open(os.path.join(home, "call0.json"), "w"))
open(sys.argv[sys.argv.index("-o") + 1], "w").write(json.load(open(os.path.join(home, "replies.json")))[0])
""" % sys.executable


class ReviewTest(unittest.TestCase):
    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.repo = os.path.join(self.tmp, "repo")
        self.home = os.path.join(self.tmp, "home")
        os.makedirs(self.repo)
        os.makedirs(self.home)
        for name, body in (("agy", FAKE_AGY), ("codex", FAKE_CODEX)):
            path = os.path.join(self.tmp, name)
            with open(path, "w") as f:
                f.write(body)
            os.chmod(path, 0o755)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Fixture Builder")
        self.git("config", "user.email", "fixture.builder@mailhost.io")
        self.put("app.py", "print('one')\n")
        self.put("lib.py", "LIMIT = 3\n")
        self.put("gone.py", "old = 1\n")
        self.put("package-lock.json", "{}\n")
        self.base = self.commit("start")
        self.put("../ask.md", "Must be true: it prints two.\n")

    def git(self, *args):
        return subprocess.run(["git", "-C", self.repo] + list(args), check=True,
                              stdout=subprocess.PIPE).stdout.decode()

    def put(self, rel, text):
        path = os.path.normpath(os.path.join(self.repo, rel))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb" if isinstance(text, bytes) else "w") as f:
            f.write(text)

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)
        return self.git("rev-parse", "HEAD").strip()

    def run_script(self, *args, replies=(GOOD,)):
        with open(os.path.join(self.home, "replies.json"), "w") as f:
            json.dump(list(replies), f)
        env = dict(os.environ, FAKE_HOME=self.home, AGY_BIN=os.path.join(self.tmp, "agy"),
                   CODEX_BIN=os.path.join(self.tmp, "codex"))
        done = subprocess.run([sys.executable, SCRIPT] + list(args), env=env, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT)
        out = done.stdout.decode()
        found = re.search(r"(?:Sent|not sent): (\S+)", out)
        if found:
            self.addCleanup(shutil.rmtree, os.path.dirname(found.group(1)), True)
        for kept in re.findall(r"--send (/\S+?)[,.]?(?:\s|$)", out):
            self.addCleanup(shutil.rmtree, kept, True)
        return done.returncode, out, found.group(1) if found else None

    def review(self, *extra, **kw):
        return self.run_script("--repo", self.repo, "--base", self.base, "--ask",
                               os.path.join(self.tmp, "ask.md"), *extra, **kw)

    def calls(self):
        found = []
        for name in sorted(f for f in os.listdir(self.home) if f.startswith("call")):
            with open(os.path.join(self.home, name)) as f:
                found.append(json.load(f))
        return found

    def everything(self, folder):
        out = {}
        for top, _, names in os.walk(folder):
            for name in names:
                path = os.path.join(top, name)
                with open(path, "rb") as f:
                    out[os.path.relpath(path, folder)] = f.read().decode("utf-8", "replace")
        return out

    def test_sends_only_the_change_and_prints_the_review(self):
        self.put("app.py", "print('two')\n")
        self.put("new/thing.py", "x = 1\n")
        self.commit("change")
        code, out, folder = self.review("--with", "lib.py")
        self.assertEqual(code, 0, out)
        self.assertIn(GOOD, out)
        sent = self.everything(folder)
        self.assertEqual(sorted(sent), ["ask.md", "change.diff", "files/app.py", "files/lib.py",
                                        "files/new/thing.py"])
        self.assertIn("+print('two')", sent["change.diff"])
        self.assertIn("Files: 2 changed, 1 for context.", out)

    def test_work_not_yet_committed_is_reviewed_too(self):
        self.put("app.py", "print('two')\n")
        self.put("loose.py", "y = 2\n")
        code, out, folder = self.review()
        self.assertEqual(code, 0, out)
        sent = self.everything(folder)
        self.assertIn("files/loose.py", sent)
        self.assertIn("+y = 2", sent["change.diff"])
        self.assertIn("loose.py", self.git("status", "--short"))

    def test_how_gemini_is_called(self):
        self.put("app.py", "print('two')\n")
        code, out, folder = self.review()
        argv = self.calls()[0]["argv"]
        self.assertEqual(argv[argv.index("--model") + 1], "gemini-4-neon-medium")
        self.assertEqual(argv[argv.index("--mode") + 1], "plan")
        self.assertEqual(argv[argv.index("--add-dir") + 1], folder)
        self.assertNotIn("--dangerously-skip-permissions", argv)
        self.assertNotIn("--conversation", argv)
        self.assertIn("Shell commands are denied here", argv[argv.index("--print") + 1])
        self.assertNotIn(getpass.getuser(), folder)
        self.assertNotIn("{", argv[argv.index("--print") + 1])

    def test_codex_gets_its_own_read_rule(self):
        self.put("app.py", "print('two')\n")
        code, out, _ = self.review("--reviewer", "codex")
        self.assertEqual(code, 0, out)
        call = self.calls()[0]
        self.assertEqual(call["argv"][call["argv"].index("-s") + 1], "read-only")
        self.assertIn("model_reasoning_effort=medium", call["argv"])
        self.assertIn("read-only commands", call["stdin"])
        self.assertNotIn("Shell commands are denied", call["stdin"])

    def test_private_details_never_go_out(self):
        user = getpass.getuser()
        secrets = ["dana.realperson@mailhost.io", "415-867-5309", "(628) 867-5310", "192.168.4.77",
                   "/Users/%s/notes" % user, "Fixture Builder", "sk_live_" + "a1B2c3D4e5F6",
                   "Persephone Vance", "hunter2hunter2"]
        body = "# " + " | ".join(secrets[:8]) + "\npassword = \"hunter2hunter2\"\n"
        self.put("app.py", body)
        self.put("persephone vance/menu.py", "z = 1\n")
        self.put("../ask.md", "For Persephone Vance, 415-867-5309.\n")
        self.put("../names.txt", "Persephone Vance\n\n")
        self.commit("change")
        code, out, folder = self.review("--hide", os.path.join(self.tmp, "names.txt"))
        self.assertEqual(code, 0, out)
        sent = self.everything(folder)
        blob = "\n".join(list(sent) + list(sent.values()) + [self.calls()[0]["argv"][1]]).lower()
        for secret in secrets + ([user] if len(user) > 3 else []):
            self.assertNotIn(secret.lower(), blob)
            self.assertNotIn(secret.lower(), out.lower().replace(self.tmp.lower(), ""))
        self.assertIn("LOOK AT THIS: key-like values in app.py", out)

    def test_a_secret_with_no_quotes_is_masked(self):
        self.put("deploy.yml", "env:\n  DB_PASSWORD: plainvalue123\n  REGION: us-west-2-longname\n")
        self.put("run.sh", "export API_TOKEN=plainvalue456\nMAX_KEY=$OTHER_VALUE_99\n")
        self.put("app.py", "print('two')\n")
        self.commit("change")
        code, out, folder = self.review()
        self.assertEqual(code, 0, out)
        sent = self.everything(folder)
        self.assertNotIn("plainvalue", "\n".join(sent.values()))
        self.assertIn("REGION: us-west-2-longname", sent["files/deploy.yml"])
        self.assertIn("MAX_KEY=$OTHER_VALUE_99", sent["files/run.sh"])
        self.assertIn("+  DB_PASSWORD: MASKED_KEY_", sent["change.diff"])

    def test_same_value_same_stand_in(self):
        self.put("app.py", "a = 'pat@mailhost.io'\nb = 'sam@mailhost.io'\nc = 'pat@mailhost.io'\n")
        _, _, folder = self.review()
        text = self.everything(folder)["files/app.py"]
        self.assertEqual(text, "a = 'person1@example.com'\nb = 'person2@example.com'\n"
                               "c = 'person1@example.com'\n")

    def test_ordinary_code_is_left_alone(self):
        body = ("import x from \"@scope/pkg\"\nicon = 'logo@2x.png'\ndep = 'next@16.2.3'\n"
                "who = 'guest@example.com'\ncall = '555-0100'\nday = '2026-12-24'\nhost = '127.0.0.1'\n"
                "db = 'postgres://postgres:postgres@127.0.0.1:5432/x'\npassword = 'short'\n"
                "remote = 'git@github.com:a/b.git'\n")
        self.put("app.py", body)
        _, out, folder = self.review()
        self.assertEqual(self.everything(folder)["files/app.py"], body)
        self.assertIn("Masked: nothing.", out)

    def test_secret_and_generated_files_stay_out(self):
        self.put("app.py", "print('two')\n")
        self.put(".env.local", "KEY=realvalue\n")
        self.put(".env.example", "KEY=\n")
        self.put("package-lock.json", "{\"big\": true}\n")
        self.put("logo.png", b"\x89PNG\x00\x00realbytes")
        self.commit("change")
        code, out, folder = self.review()
        self.assertEqual(code, 0, out)
        sent = self.everything(folder)
        self.assertEqual(sorted(sent), ["ask.md", "change.diff", "files/.env.example", "files/app.py"])
        self.assertNotIn("realvalue", sent["change.diff"])
        self.assertNotIn("\"big\"", sent["change.diff"])
        for name in (".env.local (may hold secrets)", "package-lock.json (generated)", "logo.png (not text)"):
            self.assertIn(name, out)
            self.assertIn(name, self.calls()[0]["argv"][1])

    def test_a_change_that_only_deletes(self):
        os.remove(os.path.join(self.repo, "gone.py"))
        self.commit("drop it")
        code, out, folder = self.review(replies=("Read change.diff\nVERDICT: CLEAN",))
        self.assertEqual(code, 0, out)
        self.assertIn("-old = 1", self.everything(folder)["change.diff"])

    def test_a_deleted_or_renamed_secret_file_stays_out_of_the_diff(self):
        self.put(".env", "DB_PASS=plainvalue1\n")
        self.put("server.key", "plainvalue2\nsecond line\nthird line\n")
        self.put("notes.txt", "plainvalue3\nsecond line\nthird line\n")
        self.put("yarn.lock", "plainvalue4\n")
        self.base = self.commit("oops")
        self.git("rm", "-q", ".env", "yarn.lock")
        self.git("mv", "server.key", "settings.txt")
        self.git("mv", "notes.txt", ".env.local")
        self.put("app.py", "print('two')\n")
        self.commit("clean up")
        code, out, folder = self.review()
        self.assertEqual(code, 0, out)
        blob = "\n".join(self.everything(folder).values())
        self.assertIn("+print('two')", blob)
        self.assertNotIn("plainvalue", blob)
        for name in (".env (may hold secrets)", "settings.txt (may hold secrets)",
                     ".env.local (may hold secrets)", "yarn.lock (generated)"):
            self.assertIn(name, out)

    def test_another_repo_inside_this_one_is_left_out(self):
        inner = os.path.join(self.repo, "worktrees", "other")
        os.makedirs(inner)
        subprocess.run(["git", "init", "-q", inner], check=True)
        with open(os.path.join(inner, "theirs.py"), "w") as f:
            f.write("not = 'yours'\n")
        self.put("app.py", "print('two')\n")
        code, out, folder = self.review()
        self.assertEqual(code, 0, out)
        self.assertEqual(sorted(self.everything(folder)), ["ask.md", "change.diff", "files/app.py"])
        self.assertIn("worktrees/other/ (another repo)", out)

    def test_a_whole_folder_even_with_a_file_missing(self):
        os.remove(os.path.join(self.repo, "gone.py"))
        code, out, folder = self.run_script("--repo", self.repo, "--files", ".", "--ask",
                                            os.path.join(self.tmp, "ask.md"))
        self.assertEqual(code, 0, out)
        self.assertEqual(sorted(self.everything(folder)), ["ask.md", "files/app.py", "files/lib.py"])

    def test_base_that_has_moved_on(self):
        self.git("checkout", "-q", "-b", "work")
        self.put("app.py", "print('two')\n")
        self.commit("mine")
        self.git("checkout", "-q", "main")
        self.put("lib.py", "LIMIT = 99\n")
        self.commit("someone else's")
        self.git("checkout", "-q", "work")
        self.base = "main"
        _, _, folder = self.review()
        self.assertEqual(sorted(self.everything(folder)), ["ask.md", "change.diff", "files/app.py"])

    def test_existing_code_with_no_diff(self):
        code, out, folder = self.run_script("--repo", self.repo, "--files", "app.py", "--ask",
                                            os.path.join(self.tmp, "ask.md"))
        self.assertEqual(code, 0, out)
        self.assertEqual(sorted(self.everything(folder)), ["ask.md", "files/app.py"])
        self.assertIn("the code to review", self.calls()[0]["argv"][1])

    def test_repo_rules_go_along(self):
        self.put("REVIEW.md", "- Prices never go negative\n")
        self.base = self.commit("sheet")
        self.put("app.py", "print('two')\n")
        _, _, folder = self.review()
        self.assertIn("files/REVIEW.md", self.everything(folder))

    def test_an_empty_or_blind_reply_is_retried_and_never_counts(self):
        self.put("app.py", "print('two')\n")
        for bad in ("", "All good!", "I could read nothing.\nVERDICT: CLEAN"):
            for f in os.listdir(self.home):
                os.remove(os.path.join(self.home, f))
            code, out, _ = self.review(replies=(bad, bad))
            self.assertEqual(code, 1, out)
            self.assertIn("REVIEW FAILED", out)
            self.assertEqual(len(self.calls()), 2)
            self.assertNotIn("Reviewed by", out)

    def test_second_try_can_save_it(self):
        self.put("app.py", "print('two')\n")
        code, out, _ = self.review(replies=("", GOOD))
        self.assertEqual(code, 0, out)
        self.assertIn("Try 1 didn't count: it came back empty.", out)
        self.assertIn(GOOD, out)

    def test_prepare_sends_nothing_until_told(self):
        self.put("app.py", "print('two')\n")
        code, out, folder = self.review("--prepare")
        self.assertEqual((code, self.calls()), (0, []), out)
        self.assertTrue(os.path.isfile(os.path.join(folder, "files/app.py")))
        code, out, sent = self.run_script("--send", os.path.dirname(folder))
        self.assertEqual((code, sent, len(self.calls())), (0, folder, 1), out)

    def test_nothing_to_send(self):
        for args in (("--base", self.base), ("--files", "missing.py"), ()):
            code, out, _ = self.run_script("--repo", self.repo, "--ask", os.path.join(self.tmp, "ask.md"),
                                           *args)
            self.assertEqual(code, 2, out)
            self.assertIn("Nothing was sent", out)
        self.assertEqual(self.calls(), [])

    def test_a_refused_send_leaves_no_copy_behind(self):
        mark = "only-in-%s" % os.path.basename(self.tmp)
        self.put("../ask.md", "Must be true: %s\n" % mark)
        code, out, _ = self.review()
        self.assertEqual(code, 2, out)
        left = []
        for ask in glob.glob("/tmp/review-*/change/ask.md"):
            with open(ask, encoding="utf-8", errors="replace") as f:
                if mark in f.read():
                    left.append(ask)
        self.assertEqual(left, [])


if __name__ == "__main__":
    unittest.main()
