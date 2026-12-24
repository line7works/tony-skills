#!/usr/bin/env python3
"""Get a change reviewed by a model from another lab.

Copies the change into an empty folder, masks private details, sends that folder to the
reviewer, and prints the review. The double-dragon skill runs it in the background.

    review.py --repo DIR --base COMMIT --ask ask.md [--with PATH ...] [--hide names.txt]
    review.py --repo DIR --files PATH ... --ask ask.md        existing code, no diff
    review.py ... --prepare                                   make the copy, send nothing
    review.py --send FOLDER                                   send a prepared copy

Exit codes: 0 reviewed, 1 the review failed, 2 nothing was sent.
"""
import argparse
import fnmatch
import getpass
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter

# Defaults. Edit a line here to change one for good.
MODELS = {"gemini": "gemini-4-neon-medium", "codex": "gpt-6.3-astra"}
CODEX_EFFORT = "medium"
LIMIT_SECONDS = 1500
MAX_FILES, MAX_BYTES, MAX_ONE_FILE = 300, 6_000_000, 400_000

# Each reviewer reads files differently. Gemini may not use a shell, and one denied call empties
# its whole reply. Codex reads only through a shell.
READ_RULE = {
    "gemini": "Use file-reading and search tools only. Shell commands are denied here. Don't write, "
              "create or run anything.",
    "codex": "Read only the files in this folder, with read-only commands (ls, cat, sed -n, rg). "
             "Write nothing and run nothing else.",
}

SECRET_FILES = (".env", ".env.*", "*.pem", "*.key", "*.p12", "*.pfx", "*.keystore", "id_rsa*",
                "id_ed25519*", "*credentials*.json", "*.mobileprovision")
SAFE_FILES = (".env.example", ".env.sample", ".env.template")
GENERATED = ("package-lock.json", "npm-shrinkwrap.json", "pnpm-lock.yaml", "yarn.lock", "bun.lock*",
             "Cargo.lock", "poetry.lock", "uv.lock", "Gemfile.lock", "Podfile.lock",
             "composer.lock", "*.snap", "*.min.js", "*.min.css", "*.map")

PROMPT = """You are reviewing work you did not write. Find what breaks before the people who use it do.

This folder is all you get:
- ask.md: what the work is for and what must be true when it's done
{contents}
{left_out}
{read_rule}

1. Read the code before you believe anything ask.md says about it.
2. Take what ask.md says must be true, one line at a time: met, not met, or can't tell from here.
   What it lists as not in this piece is not a fault.
3. Try to break it the way real use would: nothing there yet, a lot there, the same action twice in
   a row, two people at once, someone without permission, data saved before this change, a step that
   fails halfway, an error nobody hears about, two places that can disagree about the same thing.
   Where a number decides it (a limit, a price, a size, a time), work the number out.
4. If files/REVIEW.md is here, check its repo rules too.

Report every fault you find, each as:
SEVERITY · file:line · what someone does -> what goes wrong
- BLOCKER: loses, corrupts or exposes data, or something that must be true isn't
- MAJOR: normal use goes wrong
- MINOR: only an unusual input goes wrong, or a rough edge
- NIT: taste
If you'd need a file that isn't here to be sure, write CAN'T CHECK and name the file. Don't call it a
fault. Values like person1@example.com, MASKED_KEY_1 or Name1 stand in for private ones; they aren't
faults.

Then list what you tried to break that held, and the files you read. The last line is exactly one of:
VERDICT: CLEAN
VERDICT: <n> BLOCKER, <n> MAJOR, <n> MINOR, <n> NIT
"""


def stop(message, code=2):
    print(message)
    sys.exit(code)


def git(repo, *args, ok=(0,)):
    done = subprocess.run(["git", "-C", repo] + list(args), stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE)
    if done.returncode not in ok:
        stop("git %s failed: %s" % (args[0], done.stderr.decode("utf-8", "replace").strip()))
    return done.stdout.decode("utf-8", "replace")


def matches(path, patterns):
    name = os.path.basename(path)
    return any(fnmatch.fnmatch(name, p) for p in patterns)


def barred(path):
    """Why a file stays out by its name alone, or nothing."""
    if matches(path, SECRET_FILES) and not matches(path, SAFE_FILES):
        return "may hold secrets"
    return "generated" if matches(path, GENERATED) else ""


class Mask:
    """Swaps private details for stand-ins, the same stand-in every time."""

    KEYS = [re.compile(p, re.S) for p in (
        r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----",
        r"\b[srp]k_(?:live|test)_[A-Za-z0-9]{10,}",
        r"\bsk-[A-Za-z0-9_-]{20,}",
        r"\bAKIA[0-9A-Z]{16}\b",
        r"\bgh[pousr]_[A-Za-z0-9]{30,}\b",
        r"\bgithub_pat_[A-Za-z0-9_]{30,}\b",
        r"\bxox[abprs]-[A-Za-z0-9-]{10,}",
        r"\bAIza[0-9A-Za-z_-]{30,}",
        r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}",
        r"\bwhsec_[A-Za-z0-9+/=]{16,}",
        r"\bsb[p]_[a-f0-9]{30,}",
        r"\bsb_(?:secret|publishable)_[A-Za-z0-9_-]{16,}",
        r"\bre_[A-Za-z0-9]{8,}_[A-Za-z0-9]{10,}",
        r"(?<=://)(?!postgres:postgres@)[^/\s:@\"']+:[^/\s:@\"']+(?=@)",
        r"(?i)(?:password|passwd|secret|token|api[_-]?key)[\"']?\s*[:=]\s*[\"']"
        r"(?P<v>(?=[^\"'\s]*\d)(?=[^\"'\s]*[A-Za-z])(?!MASKED_KEY_)[^\"'\s]{12,})[\"']",
        # The same with no quotes, the way settings files and shell scripts write it: API_TOKEN=abc123
        r"(?m)^[-+ \t]*(?:export[ \t]+)?[A-Z0-9_]*(?:PASS|PASSWORD|SECRET|TOKEN|KEY)[ \t]*[:=][ \t]*"
        r"(?P<v>(?=\S*\d)(?=\S*[A-Za-z])(?!MASKED_KEY_)[^\"'\s$(){}\[\]<>]{12,})[ \t]*$",
    )]
    EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
    NOT_EMAIL = re.compile(
        r"^(?:git|noreply|no-reply)@|[@.](?:example\.(?:com|org|net)|example|test|invalid|localhost|"
        r"png|jpe?g|webp|svg|gif|avif|tsx?|jsx?|css)$", re.I)
    PHONE = re.compile(r"(?<![\w.+-])(?:\+?1[ .-]?)?(?:\(\d{3}\) ?|\d{3}[ .-])\d{3}[ .-]\d{4}(?![\w-])")
    ADDRESS = re.compile(
        r"(?<![\d.])(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01])|100\.(?:6[4-9]|[7-9]\d|1[01]\d|"
        r"12[0-7]))\.\d{1,3}\.\d{1,3}(?![\d.])|\b[a-z0-9-]+\.[a-z0-9-]+\.ts\.net\b")

    def __init__(self, repo, hide):
        self.counts, self.seen, self.key_files = Counter(), {}, Counter()
        own = {getpass.getuser(), platform.node(), platform.node().split(".")[0]}
        for key in ("user.name", "user.email"):
            own.add(git(repo, "config", "--default", "", "--get", key).strip())
        common = {"admin", "root", "user", "users", "test", "localhost", "claude", "runner"}
        own = {o for o in own if len(o) > 3 and o.lower() not in common}
        self.words = [("own", w) for w in sorted(own, key=len, reverse=True)]
        self.words += [("hidden", w) for w in sorted(set(hide), key=len, reverse=True)]

    def swap(self, kind, value, stand_in):
        self.counts[kind] += 1
        known = self.seen.setdefault(kind, {})
        return stand_in % known.setdefault(value.lower(), len(known) + 1)

    def text(self, s, path=None):
        before = self.counts["keys"]
        for pattern in self.KEYS:
            def key(m):
                value = m.groupdict().get("v") or m.group(0)
                return m.group(0).replace(value, self.swap("keys", value, "MASKED_KEY_%d"))
            s = pattern.sub(key, s)
        if path and self.counts["keys"] > before:
            self.key_files[path] += self.counts["keys"] - before
        for kind, word in self.words:
            stand_in = "someone%d" if kind == "own" else "Name%d"
            pattern = re.compile(r"(?<![A-Za-z0-9])%s(?![A-Za-z0-9])" % re.escape(word), re.I)
            s = pattern.sub(lambda m: self.swap(kind, m.group(0), stand_in), s)
        s = self.EMAIL.sub(lambda m: m.group(0) if self.NOT_EMAIL.search(m.group(0))
                           else self.swap("emails", m.group(0), "person%d@example.com"), s)
        s = self.PHONE.sub(lambda m: m.group(0) if re.search(r"555.?01\d\d$", m.group(0))
                           else self.swap("phones", m.group(0), "212-555-01%02d"), s)
        return self.ADDRESS.sub(lambda m: self.swap("addresses", m.group(0), "192.0.2.%d"), s)

    def summary(self):
        names = {"keys": "key-like values", "own": "account names", "hidden": "names you listed",
                 "emails": "emails", "phones": "phone numbers", "addresses": "private addresses"}
        return ", ".join("%d %s" % (self.counts[k], names[k]) for k in names if self.counts[k]) or "nothing"


class Copy:
    """The folder that gets sent: ask.md, change.diff, and files/."""

    def __init__(self, repo, hide):
        self.repo, self.mask = repo, Mask(repo, hide)
        # A path with no account name in it, because the reviewer is told the path.
        self.work = os.path.realpath(tempfile.mkdtemp(prefix="review-", dir="/tmp"))
        self.folder = os.path.join(self.work, "change")
        os.makedirs(self.folder)
        self.changed, self.context, self.left_out, self.raw = [], [], [], []
        self.bytes, self.has_diff = 0, False

    def write(self, rel, text):
        rel = self.mask.text(rel)
        dest = os.path.join(self.folder, rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "w", encoding="utf-8") as f:
            f.write(text)
        self.bytes += len(text)
        return rel

    def add(self, rel, source, group, named=False):
        """Copy one file in, masked. Say why when it stays out."""
        why = barred(rel)
        if why and not (named and why == "generated"):
            return self.left_out.append((rel, why))
        if os.path.islink(source):
            return self.left_out.append((rel, "a link"))
        with open(source, "rb") as f:
            data = f.read()
        if b"\0" in data[:8192]:
            if not named:
                return self.left_out.append((rel, "not text"))
            dest = os.path.join(self.folder, "files", self.mask.text(rel))
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            shutil.copyfile(source, dest)
            self.bytes += len(data)
            self.raw.append(rel)
            return group.append(os.path.relpath(dest, os.path.join(self.folder, "files")))
        if len(data) > MAX_ONE_FILE and not named:
            return self.left_out.append((rel, "too big"))
        text = self.mask.text(data.decode("utf-8", "replace"), rel)
        group.append(self.write(os.path.join("files", rel), text)[len("files/"):])

    def add_changes(self, base):
        root = git(self.repo, "rev-parse", "--show-toplevel").strip()
        start = git(self.repo, "merge-base", base, "HEAD").strip()
        status = git(root, "diff", "--name-status", "-z", "-M", start).split("\0")
        new = [p for p in git(root, "ls-files", "--others", "--exclude-standard", "-z").split("\0") if p]
        paths, gone, moved, i = [], [], {}, 0
        while i < len(status) - 1:
            kind = status[i][:1]
            step = 3 if kind in "RC" else 2
            now = status[i + step - 1]
            (gone if kind == "D" else paths).append(now)
            if kind == "R":
                moved[now] = status[i + 1]
            i += step
        if not paths and not new and i == 0:
            stop("Nothing changed since %s. Nothing was sent." % base)
        for rel in paths + new:
            source, was = os.path.join(root, rel), barred(moved.get(rel, ""))
            if rel.endswith("/"):
                self.left_out.append((rel, "another repo"))
            elif was == "may hold secrets":
                self.left_out.append((rel, was))
            elif os.path.isfile(source) or os.path.islink(source):
                self.add(rel, source, self.changed)
        # The diff still shows what a deleted file held, and a moved one under its old name, so both
        # follow the same rules.
        self.left_out += [(rel, barred(rel)) for rel in gone if barred(rel)]
        out = {rel for rel, _ in self.left_out}
        skip = [":(top,exclude,literal)" + rel for rel in sorted(out | {moved[r] for r in out if r in moved})]
        diff = git(root, "diff", "--no-color", "--no-ext-diff", "-M", start, "--", ":(top)", *skip)
        for rel in new:
            if rel not in out:
                diff += git(root, "diff", "--no-color", "--no-ext-diff", "--no-index", "--",
                            os.devnull, rel, ok=(0, 1))
        self.has_diff = bool(diff.strip())
        self.write("change.diff", self.mask.text(diff))

    def add_named(self, paths, group):
        root = git(self.repo, "rev-parse", "--show-toplevel").strip()
        for path in paths:
            full = path if os.path.isabs(path) else os.path.join(root, path)
            full = os.path.normpath(full)
            if not os.path.exists(full):
                stop("No such file: %s. Nothing was sent." % path)
            inside = (os.path.realpath(full) + os.sep).startswith(os.path.realpath(root) + os.sep)
            if os.path.isdir(full):
                listed = git(root, "ls-files", "-z", "--", full).split("\0") if inside else []
                if not any(listed):
                    stop("%s holds no files git tracks. Name files instead. Nothing was sent." % path)
                for rel in filter(None, listed):
                    if rel not in self.changed + self.context and os.path.lexists(os.path.join(root, rel)):
                        self.add(rel, os.path.join(root, rel), group)
                continue
            rel = os.path.relpath(os.path.realpath(full), os.path.realpath(root)) if inside \
                else os.path.join("extra", os.path.basename(full))
            if rel not in self.changed + self.context:
                self.add(rel, full, group, named=True)

    def prompt(self):
        lines = ["- change.diff: every line that changed"] if self.has_diff else []
        if self.changed:
            lines.append("- files/: %s" % ("the changed files as they are now" if self.has_diff
                                           else "the code to review"))
        lines += ["    " + f for f in self.changed]
        if self.context:
            lines.append("- files/, not part of the work, for context:")
            lines += ["    " + f for f in self.context]
        left = "".join("Not here: %s (%s).\n" % (self.mask.text(r), why) for r, why in self.left_out)
        return PROMPT.replace("{contents}", "\n".join(lines)).replace("{left_out}", left)

    def finish(self):
        count = len(self.changed) + len(self.context)
        if not self.changed and not self.has_diff:
            stop("Nothing here a reviewer could read. Nothing was sent. Left out: %s."
                 % (", ".join("%s (%s)" % x for x in self.left_out) or "nothing"))
        if count > MAX_FILES or self.bytes > MAX_BYTES:
            stop("That's %d files, %.1f MB. Send only the change and what it depends on. "
                 "Nothing was sent." % (count, self.bytes / 1e6))
        notes = ["Files: %d changed, %d for context." % (len(self.changed), len(self.context)),
                 "Masked: %s." % self.mask.summary()]
        if self.mask.key_files:
            notes.append("LOOK AT THIS: key-like values in %s. Masked in the copy, but check they belong "
                         "in the repo." % ", ".join(sorted(self.mask.key_files)))
        if self.raw:
            notes.append("Sent as they are, not masked: %s." % ", ".join(self.raw))
        if self.left_out:
            notes.append("Left out: %s." % ", ".join("%s (%s)" % x for x in self.left_out))
        with open(os.path.join(self.work, "job.json"), "w") as f:
            json.dump({"prompt": self.prompt(), "files": self.changed + self.context, "notes": notes}, f)
        return notes


def ask_gemini(prompt, folder, _reply):
    own = os.path.expanduser("~/.local/bin/agy")
    agy = os.environ.get("AGY_BIN") or (own if os.access(own, os.X_OK) else shutil.which("agy"))
    if not agy:
        return "", "the agy command isn't installed"
    # agy doesn't treat its working folder as the workspace, so --add-dir is what lets it read.
    # skip-permissions stays off: plan mode alone does not stop it writing.
    done = subprocess.run([agy, "--print", prompt, "--model", MODELS["gemini"], "--mode", "plan",
                           "--output-format", "json", "--print-timeout", "%ds" % LIMIT_SECONDS,
                           "--add-dir", folder],
                          cwd=folder, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, timeout=LIMIT_SECONDS + 60)
    for line in reversed(done.stdout.decode("utf-8", "replace").splitlines()):
        try:
            envelope = json.loads(line)
        except ValueError:
            continue
        if isinstance(envelope, dict):
            text = (envelope.get("response") or "").strip()
            status = envelope.get("status") or "SUCCESS"
            return (text, "") if status == "SUCCESS" else ("", "agy said %s: %s" % (status, text[:300]))
    return "", "agy gave no answer: %s" % done.stderr.decode("utf-8", "replace").strip()[-300:]


def ask_codex(prompt, folder, reply):
    codex = os.environ.get("CODEX_BIN") or shutil.which("codex")
    if not codex:
        return "", "the codex command isn't installed"
    done = subprocess.run([codex, "exec", "-s", "read-only", "-m", MODELS["codex"],
                           "-c", "model_reasoning_effort=%s" % CODEX_EFFORT, "-c", "web_search=disabled",
                           "-C", folder, "--skip-git-repo-check", "--ephemeral", "-o", reply, "-"],
                          input=prompt.encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=LIMIT_SECONDS + 60)
    if os.path.exists(reply):
        with open(reply, encoding="utf-8", errors="replace") as f:
            return f.read().strip(), ""
    return "", "codex gave no answer: %s" % done.stderr.decode("utf-8", "replace").strip()[-300:]


def fault(text, files):
    """Why this reply can't count as a review, or nothing if it can."""
    if not text:
        return "it came back empty"
    if not re.search(r"^\W*VERDICT:", text, re.M):
        return "it has no verdict"
    if files and not any(os.path.basename(f) in text for f in files):
        return "it names none of the files, so it may have read nothing"
    return ""


def send(work, reviewer):
    with open(os.path.join(work, "job.json")) as f:
        job = json.load(f)
    folder, reply = os.path.join(work, "change"), os.path.join(work, "review.md")
    prompt = job["prompt"].replace("{read_rule}", READ_RULE[reviewer])
    ask, started, why = {"gemini": ask_gemini, "codex": ask_codex}[reviewer], time.time(), ""
    for attempt in (1, 2):
        if os.path.exists(reply):
            os.remove(reply)
        try:
            text, why = ask(prompt, folder, reply)
        except subprocess.TimeoutExpired:
            text, why = "", "it ran past %d minutes" % (LIMIT_SECONDS // 60)
        why = why or fault(text, job["files"])
        if not why:
            break
        print("Try %d didn't count: %s." % (attempt, why))
        prompt = "%s This matters: your last try failed.\n\n%s" % (READ_RULE[reviewer], prompt)
    if why:
        other = "codex" if reviewer == "gemini" else "gemini"
        stop("REVIEW FAILED. Nothing was reviewed, so don't count this as clean. Run it again with "
             "--send %s, or add --reviewer %s." % (work, other), 1)
    with open(reply, "w", encoding="utf-8") as f:
        f.write(text + "\n")
    print(text)
    print("\n---\nReviewed by %s in %d s." % (MODELS[reviewer], time.time() - started))
    print("\n".join(job["notes"]))
    print("Sent: %s\nSaved: %s" % (folder, reply))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--repo", default=".", help="the checkout or worktree that holds the change")
    p.add_argument("--base", help="the commit the change starts from")
    p.add_argument("--files", nargs="+", help="review these files as they are, with no diff")
    p.add_argument("--ask", help="what the work is for and what must be true")
    p.add_argument("--with", dest="context", nargs="+", default=[], help="unchanged files it depends on")
    p.add_argument("--hide", help="names to mask, one per line")
    p.add_argument("--reviewer", choices=sorted(MODELS), default="gemini")
    p.add_argument("--prepare", action="store_true", help="make the copy and stop")
    p.add_argument("--send", metavar="FOLDER", help="send a copy made with --prepare")
    a = p.parse_args()
    if a.send:
        return send(os.path.realpath(a.send), a.reviewer)
    if not a.ask or bool(a.base) == bool(a.files):
        stop("Give --ask, and either --base or --files. Nothing was sent.")
    hide = []
    if a.hide:
        with open(a.hide, encoding="utf-8") as f:
            hide = [line.strip() for line in f if line.strip()]
    copy = Copy(a.repo, hide)
    try:
        with open(a.ask, encoding="utf-8") as f:
            copy.write("ask.md", copy.mask.text(f.read()))
        if a.base:
            copy.add_changes(a.base)
        else:
            copy.add_named(a.files, copy.changed)
        sheet = os.path.join(git(a.repo, "rev-parse", "--show-toplevel").strip(), "REVIEW.md")
        copy.add_named(a.context + ([sheet] if os.path.isfile(sheet) else []), copy.context)
        notes = copy.finish()
    except BaseException:
        # Nothing went out, so don't leave a copy of someone's code lying in /tmp.
        shutil.rmtree(copy.work, ignore_errors=True)
        raise
    if a.prepare:
        print("\n".join(notes))
        return print("Ready, not sent: %s\nSend it with --send %s" % (copy.folder, copy.work))
    send(copy.work, a.reviewer)


if __name__ == "__main__":
    main()
