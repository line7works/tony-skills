#!/usr/bin/env python3
"""Look at every layer a project lives in. Reads only; changes nothing.

  look.py sunrise <Name> <slug> <shortcut>    what is already taken, and any /blueprint plan waiting
  look.py sunset <name>                       where the project lives, and what is unsaved

A lookup that fails says "could not check", never "free" or "none". Key values and connection strings are never
printed, only the names of the variables that hold them.
"""
import json
import os
import plistlib
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HOME = Path.home()
DEV = HOME / "Developer"
MEMORY = HOME / ".claude/projects/-Users-tonycoon/memory"
SHORTCUTS = HOME / ".config/zsh/project-shortcuts.zsh"
OWNER = "tiny-tunnel-dot"
SKIP = {"node_modules", ".git", ".next", "dist", "build", ".venv", "DerivedData"}
DB_VAR = re.compile(r"^\s*(?:export\s+)?(\w+)\s*=\s*[\"']?(postgres(?:ql)?://\S+)")
DB_PACKAGE = re.compile(r'"(@neondatabase/\w+|@supabase/[\w-]+|@vercel/postgres|pg|postgres|prisma|drizzle-orm)"')
HOSTS = {"wrangler.toml": "Cloudflare", "wrangler.jsonc": "Cloudflare", "netlify.toml": "Netlify", "fly.toml": "Fly", "render.yaml": "Render"}


def run(*cmd, cwd=None):
    """(exit code, stdout, stderr); code is None when the command is missing or hangs."""
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=40, stdin=subprocess.DEVNULL)
        return r.returncode, r.stdout.rstrip(), r.stderr.strip()       # keep leading spaces: git status starts lines with one
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, "", type(e).__name__


def key(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def short(path):
    return str(path).replace(str(HOME), "~")


def named(folder, wanted):
    """Entries of a folder whose name is the wanted one, whatever its case, hyphens or spaces."""
    return [p for p in sorted(folder.iterdir()) if key(p.stem if p.is_file() else p.name) == wanted] if folder.is_dir() else []


def last_line(text):
    return (text.splitlines() or ["no answer"])[-1][:160]


def show(label, lines):
    lines = [lines] if isinstance(lines, str) else (lines or ["none"])
    for i, line in enumerate(lines):
        print("%-11s %s" % (label if i == 0 else "", line))


def walk(repo, depth=5):
    for folder, dirs, files in os.walk(repo):
        here = Path(folder)
        dirs[:] = [d for d in dirs if d not in SKIP] if len(here.relative_to(repo).parts) < depth else []
        for f in files:
            yield here / f


# ------------------------------------------------------------------ sunrise

def github_free(name):
    code, _, err = run("gh", "repo", "view", "%s/%s" % (OWNER, name), "--json", "name")
    if code == 0:
        return "TAKEN: %s/%s exists" % (OWNER, name)
    return "free: %s/%s" % (OWNER, name) if "Could not resolve to a Repository" in err else "could not check: " + last_line(err)


def vercel_free(slug):
    code, out, err = run("vercel", "project", "inspect", slug)
    if code == 0:
        return "TAKEN: a project named %s exists" % slug
    return "free: " + slug if "project_not_found" in out + err else "could not check: " + last_line(err or out)


def shortcut_free(word):
    code, out, _ = run("zsh", "-ic", "type -a -- " + word)
    if code is None:
        return "could not check"
    hits = [l for l in re.sub(r"\x1b\][^\x07]*\x07|\x1b\[[0-9;?]*[a-zA-Z]", "", out).splitlines() if l.startswith(word + " is ")]
    return "TAKEN: " + hits[0] if hits else "free: " + word


def logins():
    gh = run("gh", "api", "user", "--jq", ".login")
    vc = run("vercel", "whoami")
    who = [run("git", "config", k)[1] for k in ("user.name", "user.email")]
    return "GitHub %s · Vercel %s · git %s" % (gh[1] if gh[0] == 0 else "NOT SIGNED IN", last_line(vc[1]) if vc[0] == 0 else "NOT SIGNED IN",
                                               " ".join(who) if all(who) else "NAME OR EMAIL NOT SET")


def plans(slug):
    """/blueprint saves ~/Documents/<topic>-plan.md when there is no repo yet, titled "# <Topic>: build plan (<date>)"."""
    found = []
    for f in sorted((HOME / "Documents").glob("*-plan.md")):
        title = next((l for l in f.read_text(errors="replace").splitlines() if l.startswith("# ")), "")
        if "build plan" not in title.lower():
            continue
        topic, date = f.name[:-len("-plan.md")], re.search(r"\d{4}-\d\d-\d\d", title)
        found.append("%s -> docs/plans/%s-%s.md  (%s)" % (short(f), date.group() if date else "<no date in its title>", topic,
                                                       "named for this project" if topic == slug else "another name, ask: " + title[2:]))
    return found


def sunrise(name, slug, shortcut):
    note = MEMORY / ("project_%s.md" % slug.replace("-", "_"))
    folder = [short(p) for d in (DEV, DEV / "_archive") for p in named(d, key(name))]
    with ThreadPoolExecutor() as pool:
        jobs = {"github": pool.submit(github_free, name), "vercel": pool.submit(vercel_free, slug),
                "shortcut": pool.submit(shortcut_free, shortcut), "logins": pool.submit(logins)}
        show("folder", ["TAKEN: " + f for f in folder] or "free: ~/Developer/" + name)
        show("github", jobs["github"].result())
        show("vercel", jobs["vercel"].result())
        show("memory", "TAKEN: " + note.name if note.exists() else "free: " + note.name)
        show("shortcut", jobs["shortcut"].result() + ("" if SHORTCUTS.exists() else "  (no shortcuts file on this Mac: skip the shortcut)"))
        show("logins", jobs["logins"].result())
        show("plans", plans(slug))
        show("idea", ["%s is a parked note about this: read it" % short(p) for p in named(DEV / "_ideas", key(name))])


# ------------------------------------------------------------------ sunset

def git_lines(repo):
    """The repo and each extra checkout of it, with whatever exists only on this Mac."""
    listing = run("git", "worktree", "list", "--porcelain", cwd=repo)[1]
    trees = [Path(b.splitlines()[0][9:]) for b in listing.split("\n\n") if b.startswith("worktree ")] or [repo]
    remote = run("git", "config", "--get", "remote.origin.url", cwd=repo)[1]
    lines, unsaved = [], []
    if trees[0].resolve() != repo.resolve():
        unsaved.append("%s is only an extra checkout of %s; sunset that one instead" % (short(repo), short(trees[0])))
    for t in trees:
        if not t.is_dir():
            lines.append("%s  (extra checkout, folder is gone)" % short(t))
            continue
        branch = run("git", "branch", "--show-current", cwd=t)[1] or "no branch"
        loose = run("git", "status", "--porcelain", cwd=t)[1].splitlines()
        lines.append("%s  (%s%s)" % (short(t), branch, "" if t == trees[0] else ", extra checkout"))
        if loose:
            unsaved.append("%s: %d uncommitted: %s" % (short(t), len(loose), ", ".join(l[3:] for l in loose[:6])))
        if branch == "no branch" and remote and run("git", "log", "--oneline", "HEAD", "--not", "--remotes", "--branches", cwd=t)[1]:
            unsaved.append("%s: commits on no branch" % short(t))
    if remote:
        ahead = run("git", "log", "--branches", "--not", "--remotes", "--format=%S: %h %<(60,trunc)%s", cwd=repo)[1].splitlines()
        if ahead:
            unsaved.append("%d commits never pushed:" % len(ahead))
            unsaved += ["  " + re.sub(r"^refs/heads/", "", l).rstrip() for l in ahead[:8]] + (["  ..."] if len(ahead) > 8 else [])
    else:
        lines.append("no remote: this Mac has the only copy" if listing else "not a git repo: this folder is the only copy")
    stash = run("git", "stash", "list", cwd=repo)[1].splitlines()
    if stash:
        lines.append("%d stashed changes, which move with the repo" % len(stash))
    return lines, unsaved, remote


def github(remote):
    m = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?$", remote)
    if not m:
        return ["not on GitHub: " + remote] if remote else []
    code, out, err = run("gh", "repo", "view", m.group(1), "--json", "isArchived,visibility")
    if code != 0:
        return ["%s, could not check: %s" % (m.group(1), last_line(err))]
    info = json.loads(out)
    code, page, _ = run("gh", "api", "repos/%s/pages" % m.group(1), "--jq", ".html_url")
    return ["%s, %s, %s" % (m.group(1), info["visibility"].lower(), "ALREADY ARCHIVED" if info["isArchived"] else "live")] + (
        ["its public site stays up after archiving: " + page] if code == 0 and page.startswith("http") else [])


def vercel(repo, wanted, files):
    lines = []
    for f in files:
        if f.name == "project.json" and f.parent.name == ".vercel":
            lines.append("%s  (linked in %s)" % (json.loads(f.read_text()).get("projectName", "name not saved"), short(f.parent)))
    if lines:
        return lines
    code, out, err = run("vercel", "project", "ls", "-a", "--json")
    if code != 0:
        return ["no link in the repo, and could not list projects: " + last_line(err or out)]
    names = [p["name"] for p in json.loads(out)["projects"]]
    like = [n for n in names if wanted in key(n) or key(n) in wanted]
    return ["%s  (by name only: confirm it is this project)" % n for n in like] or (
        ["no link in the repo and no project with this name. All projects: " + ", ".join(names)] if any(f.name == "vercel.json" for f in files) else [])


def database(files):
    """One line per database, with the variable that holds its direct address (the one pg_dump needs)."""
    seen, lines, live = set(), [], False
    for f in files:
        if not f.name.startswith(".env") or "example" in f.name:
            continue
        found = [m.groups() for m in map(DB_VAR.match, f.read_text(errors="replace").splitlines()) if m]
        host = re.sub(r"^.*@|[:/?].*$", "", found[0][1]) if found else ""
        if not found or host.replace("-pooler", "") in seen:
            continue
        seen.add(host.replace("-pooler", ""))
        if host in ("localhost", "127.0.0.1", "[::1]"):
            lines.append("a local test copy only, in %s" % short(f))
            continue
        live = True
        direct = [v for v, _ in found if re.search(r"NON_POOLING|UNPOOLED|DIRECT", v)] or [v for v, url in found if not re.search(r"-pooler\.|:6543", url)]
        kind = "Neon" if "neon.tech" in host else "Supabase" if "supabase" in host else host
        lines.append("%s, in %s: %s" % (kind, short(f), "direct address in " + direct[0] if direct else "pooled address only, in " + found[0][0]))
    uses = sorted({m for f in files if f.name == "package.json" for m in DB_PACKAGE.findall(f.read_text(errors="replace"))})
    if uses and not live:
        lines.append("the code uses %s, but the real database's address isn't on this Mac: pull the env from Vercel, or look for it" % ", ".join(uses))
    return lines


def schedules(repo, wanted):
    place, lines = str(repo), []
    ours = lambda text: place in text or "Developer/%s" % repo.name in text or wanted in key(text)
    lines += ["cron: " + l for l in run("crontab", "-l")[1].splitlines() if l.strip() and not l.startswith("#") and ours(l)]
    for f in sorted((HOME / "Library/LaunchAgents").glob("*.plist")):
        try:
            data = plistlib.loads(f.read_bytes())
        except Exception:                                      # a damaged plist is still worth naming if its name matches
            data = {}
        if ours(json.dumps(data, default=str)) or wanted in key(f.stem):
            lines.append("launch job: %s  (%s)" % (data.get("Label", f.stem), short(f)))
    return lines


def loose_ends(repo, wanted, files):
    ends = ["%s hosting (%s)" % (HOSTS[f.name], short(f)) for f in files if f.name in HOSTS]
    ends += [short(p) for p in named(HOME / ".config", wanted)]
    try:
        servers = json.loads((HOME / ".claude.json").read_text()).get("mcpServers", {})
        ends += ["tool server %s in ~/.claude.json runs from this repo" % n for n, s in servers.items() if str(repo) in json.dumps(s)]
    except (OSError, ValueError):
        pass
    app, busy = "", set()
    for l in run("lsof", "-d", "cwd", "-Fcn")[1].splitlines():
        if l.startswith("c"):
            app = l[1:]
        elif l.startswith("n") and (l[1:] + "/").startswith(str(repo) + "/"):
            busy.add(app)
    return ends + (["running in it right now: " + ", ".join(sorted(busy))] if busy else [])


def sunset(name):
    wanted = key(name)
    repos = [p for p in named(DEV, wanted) if p.is_dir()]
    if len(repos) != 1:
        like = [short(p) for p in sorted(DEV.iterdir()) if p.is_dir() and (wanted in key(p.name) or key(p.name) in wanted) and key(p.name)]
        show("repo", "%s in ~/Developer. Close names: %s" % ("none" if not repos else "more than one", ", ".join(like) or "none"))
        show("archive", [short(p) for p in named(DEV / "_archive", wanted)])
        repo, files = DEV / name, []
    else:
        repo = repos[0]
        files = list(walk(repo))
        with ThreadPoolExecutor() as pool:
            lines, unsaved, remote = git_lines(repo)
            jobs = {"github": pool.submit(github, remote), "vercel": pool.submit(vercel, repo, wanted, files),
                    "loose ends": pool.submit(loose_ends, repo, wanted, files)}
            show("repo", lines)
            show("UNSAVED", unsaved or "nothing")
            spot = DEV / "_archive" / repo.name
            show("archive", "TAKEN: %s already exists" % short(spot) if spot.exists() else "free: " + short(spot))
            show("github", jobs["github"].result())
            show("vercel", jobs["vercel"].result())
            show("database", database(files))
            show("loose ends", jobs["loose ends"].result())
    show("schedules", schedules(repo, wanted) + ["cloud schedules: not visible from here"])
    index = (MEMORY / "MEMORY.md").read_text().splitlines() if (MEMORY / "MEMORY.md").exists() else []
    notes = [p for p in sorted(MEMORY.glob("*.md")) if wanted in key(p.stem) and p.name not in ("MEMORY.md",)]
    show("home note", ["%s%s" % (p.name, "".join("  (MEMORY.md line %d)" % (i + 1) for i, l in enumerate(index) if "](%s)" % p.name in l)) for p in notes])
    stores = [p for p in sorted((HOME / ".claude/projects").iterdir()) if p.name.lower().endswith("-developer-" + re.sub(r"[^a-zA-Z0-9]", "-", repo.name).lower())]
    show("own notes", ["%s  (%d)" % (short(p / "memory"), len(list((p / "memory").glob("*.md")))) for p in stores if (p / "memory").is_dir()])
    shortcuts = SHORTCUTS.read_text().splitlines() if SHORTCUTS.exists() else []
    show("shortcuts", [l for l in shortcuts if re.search(r"^\s*alias .*~/Developer/%s/?[\"']" % re.escape(repo.name), l)])


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "sunrise":
        sunrise(*sys.argv[2:])
    elif len(sys.argv) == 3 and sys.argv[1] == "sunset":
        sunset(sys.argv[2])
    else:
        sys.exit(__doc__)
