---
name: sunrise
description: >-
  Starts a new project everywhere it needs to live, in one go: local repo with its starter files, private
  GitHub repo, Vercel, database, memory note and terminal shortcut, and finishes with it live. Use when the
  user types /sunrise, or wants to start, spin up, kick off, bootstrap, scaffold or formalize a project, or
  to turn an idea or a prototype folder into a real one. Shows a preview first and waits for a go. Not for
  planning what to build (/blueprint) or archiving a project (/sunset).
argument-hint: "<name> [what it is] [--dry-run]"
---

# Sunrise

Take a project from an idea to a running start: every layer it needs, wired together and proven live.
/sunset is the way back.

Flags, or the same in plain words: `--dry-run` stops at the preview. `--promote <folder>` adopts an existing
folder. `--type <kind>`, `--public`, `--db neon`, `--no-db`, `--no-vercel`, `--no-github`.

## 1. Look, preview, wait

Play the cue. It's only decoration, so ignore any error:
`afplay ${CLAUDE_PLUGIN_ROOT}/assets/rise.wav >/dev/null 2>&1 & python3 ${CLAUDE_PLUGIN_ROOT}/assets/sun_bar.py rise`

Pick the names:

- `<Name>`: the folder and the GitHub repo, in the user's own casing, hyphens for spaces.
- `<slug>`: the same in lowercase, for Vercel, the database and the memory note.
- `<shortcut>`: two to five lowercase letters they'll type to jump to the repo. Suggest one.

`python3 ${CLAUDE_PLUGIN_ROOT}/assets/look.py sunrise <Name> <slug> <shortcut>` shows what's taken, whether
the logins work, and any `/blueprint` plan waiting in `~/Documents`.

A shortcut that's TAKEN only needs another suggestion. Any other TAKEN stops the run: say what's there and
offer to adopt it or use another name, because sunrise overwrites nothing. If it's left from an earlier run
of this same sunrise that died partway, carry on from there. "Could not check" doesn't mean free.

The kind of project decides the layers, unless the user says otherwise:

| Kind | Vercel | Database |
|---|---|---|
| Web app, monorepo | yes | yes |
| Static site | yes | no |
| Phone or desktop app | holds the database keys; a placeholder page keeps its build passing | yes |
| Library, script, command-line tool | no | no |

Put everything in one message: the preview, with a line for every layer, "none" included, and any question
you still have, such as what the project is in one line. A waiting plan named for this project moves on
the go. For any other plan, ask if it belongs here, and leave it where it is unless they say yes.

```
SUNRISE PREVIEW: <Name>     "<what it is, in their words>"
<kind>  ·  <private | public>  ·  shortcut <shortcut>
────────────────────────────────────────────────────────────
Repo      ~/Developer/<Name>, from <starter>, plus README, AGENTS.md, CLAUDE.md,
          .gitignore, .env.example and docs/
Plan      ~/Documents/<topic>-plan.md -> docs/plans/<date>-<topic>.md
GitHub    tiny-tunnel-dot/<Name>, merge commits only; one push, at the end
Invite    <login>, <write | admin>
Vercel    <slug>, deploys on every push to main
Database  Supabase, <slug>-db; keys in .env.local
Tools     .mcp.json: <server>
Memory    project_<slug_with_underscores>.md and its line in MEMORY.md
Shortcut  <shortcut> -> ~/Developer/<Name>
Live      https://<slug>.vercel.app
────────────────────────────────────────────────────────────
Nothing existing is overwritten. Say "go", or tell me what to change.
```

Wait for the go. It covers what the preview shows.

## 2. Build

Keep this order: every step before the push edits files that the push carries.

**Repo.** Use the stack's own starter, without prompts, on branch `main`. `create-next-app` refuses capital
letters, so create it as `<slug>` and rename the folder. A starter may already have made a git repo, a commit
and an `AGENTS.md`; keep any block marked with BEGIN and END comments at the top of that file and put ours
below. Then add these and nothing more, merging with what's there:

- `AGENTS.md`, from the template at the end.
- `CLAUDE.md`, holding the single line `@AGENTS.md`. If a promoted folder keeps its instructions there, move
  them into `AGENTS.md` and show the user the result before you write it.
- `README.md`: the name, what it is, how to run it.
- `.env.example`: the keys without values. Starters ignore `.env*`, so `.gitignore` ends with
  `!.env.example`.
- `docs/.gitkeep`.

Move the plan in if there is one, then commit.

**GitHub.** `gh repo create tiny-tunnel-dot/<Name> --private --source=. --remote=origin`, without pushing.
Allow merge commits only:
`gh api -X PATCH repos/tiny-tunnel-dot/<Name> -F allow_squash_merge=false -F allow_rebase_merge=false`.
Invite the person the global rules name for new repos, at the level they give, and check the invitation is
there. If the rules name nobody, ask.

**Vercel.** `vercel link --yes --project <slug>`, which connects the GitHub repo too. It also adds `.env*` to
the end of `.gitignore` and hides `.env.example` again, so make `!.env.example` the last line afterwards.

**Database.** `vercel integration add supabase --name <slug>-db -m region=sfo1` creates it, connects it and
writes `.env.local`. If the answer says `action_required`, Vercel wants its terms accepted once: give the user
the link, do the memory note and shortcut meanwhile, then run the retry command it gave you. In a monorepo or
a desktop app, pull the keys into the app's folder: `vercel env pull apps/<app>/.env.local`. If `.env.local`
has no database address, it isn't connected; stop there.

For Supabase, also add the server the global rules name for new databases to `.mcp.json`, under
`mcpServers`: `{"type": "http", "url": "https://mcp.supabase.com/mcp"}`. It signs in through the browser, so no
token goes in the file. Keep whatever else is in there. Ask if the rules name no server, or if that name
already has other settings.

**The push.** First look at what will be committed: no env file except `.env.example`, no `.vercel/`, no keys.
Commit, run `git push -u origin main`, and check that GitHub's `main` is the same commit. This is the only
push to `main`. Any later fix, a broken deploy included, goes on a branch and waits for the user's word.

**Live.** The push starts the first deploy. The proof is `https://<slug>.vercel.app` answering 200. The longer
addresses with a hash in them answer 401 by design. If someone else has that name, `vercel inspect` shows the
real one. With no site, the proof is the project's own build or tests passing.

**Memory and shortcut.** Write `~/.claude/projects/-Users-tonycoon/memory/project_<slug_with_underscores>.md`:
frontmatter with `name`, a one-line `description` and `metadata: type: project`, then what it is, where the
repo is, its shortcut, and that its status lives in the repo. Add its line under the active projects in that
folder's `MEMORY.md`. Append `alias <shortcut>="cd ~/Developer/<Name>"` to
`~/.config/zsh/project-shortcuts.zsh` in exactly that shape, because /sunset finds it by the folder. Leave
`~/.zshrc` alone: it holds a live key. `zsh -ic 'alias <shortcut>'` proves it works.

## 3. Report

Say what's live and where, and give the exact error for anything that failed. To start work they run
`source ~/.zshrc` or open a new tab, then type the shortcut. If you wrote `.mcp.json`, the first session in the
repo asks them to approve that server. End with this, filled in, to paste into their other AI apps:

```
I've started a new project, "<Name>", as of <date>. What it is: <their words>.
Repo: tiny-tunnel-dot/<Name> (private). Live at: <address>. Database: <provider>.
Treat it as active: suggest work on it and include it in active-project lists. Its status lives in the repo.
```

## AGENTS.md template

Fill it from the run, and leave out any line you can't fill. Add a Conventions or Footguns section when the
first real one turns up.

```markdown
# <Name>
<!-- verified: <date> -->

<What it is, in the user's words.> <Stack.>

## Commands
- Run: `<command>` · Build: `<command>` · Typecheck: `<command>`
- Test one file: `<command>`
- Env: `vercel env pull <path>` writes the keys; `.env.example` lists them

## Where to look
- Build plans: `docs/plans/` · Hand-offs: `docs/handoffs/`

## Gates
- Work on a branch, then open a PR. Never push to `main`.
- Merge with a merge commit, from the terminal or OpenBot. Never squash, rebase or use GitHub Desktop.
```
