---
name: sunset
description: >-
  Archives a project the user is done with, everywhere it lives: database, schedules, local repo,
  terminal shortcut, GitHub, Vercel and memory notes. Nothing is deleted, and all of it can come back.
  Use when the user types /sunset, says a project is dead or done, or wants to retire, shelve, mothball,
  archive or wind one down. Shows a preview first and waits for a go. Not for starting a project
  (/sunrise).
argument-hint: "<project> [why] [--dry-run]"
---

# Sunset

Retire a project everywhere it lives, so nothing keeps running and all of it can come back. Move, pause,
archive or back up. Delete nothing, and never drop a database: its data isn't in git or anywhere else.

Flags, or the same in plain words: `--dry-run` stops at the preview. `--keep-local`, `--keep-github`,
`--keep-vercel` and `--keep-db` leave that layer alone.

## 1. Look, preview, wait

Play the cue. It's only decoration, so ignore any error:
`afplay ${CLAUDE_PLUGIN_ROOT}/assets/set.wav >/dev/null 2>&1 & python3 ${CLAUDE_PLUGIN_ROOT}/assets/sun_bar.py set`

`python3 ${CLAUDE_PLUGIN_ROOT}/assets/look.py sunset <project>` finds the project's layers and anything
unsaved. Check what it can't see:

- **Cloud schedules.** `RemoteTrigger`, action `list`; search the long answer for the project's names.
  `CronList` only shows jobs made in this session.
- **A site or database under another name.** If the README or the code mentions one the script didn't
  find, look for it before you write "none".
- **Loose ends** that archiving won't stop. Show these and leave them alone: public pages (GitHub Pages,
  claude.ai, the arcade), copies on the user's other Macs, keys at outside services, and notes that still
  treat the project as running.

**Unsaved work stops the sunset, even after a go.** That's anything the script lists under UNSAVED, in the
repo or an extra checkout of it. Say exactly what it is and let the user choose: commit it on a new local
branch (`sunset/save-<date>`, never `main`), have it pushed, or archive it as it is. Archiving makes GitHub
read-only, so whatever isn't pushed by then lives only on this Mac.

Then show the preview, with a line for every layer, "none" included. Ask why they're retiring the project
if they haven't said, because their words go in the record.

```
SUNSET PREVIEW: <Name>     why: "<their words>"
────────────────────────────────────────────────────────────
Database   <provider>, backed up into the repo, then left to idle
Schedules  <each one, turned off>
Repo       ~/Developer/<Name> -> ~/Developer/_archive/<Name>   (<all pushed / saved on a branch / as it is>)
Shortcut   <alias>, removed
GitHub     <owner>/<repo>, archived (read-only)
Vercel     <project>, paused
Memory     <home note> marked archived, with the record; <n> of the project's own notes saved
Left to you  <loose ends>
────────────────────────────────────────────────────────────
Nothing is deleted. Say "go", or tell me what to change.
```

Wait for the go. It covers what the preview shows and nothing else; a push needs its own word.

## 2. Save

If there's anything to save, it goes in `.sunset/` inside the repo. Add `/.sunset/` to the repo's
`.git/info/exclude`, so a revived project can't commit its own database.

- **Database.** Do this first, because it's the step most likely to fail. Run `pg_dump` on the direct
  address, not the pooled one, reading the address from its env file in the same command so it never shows
  on screen. With no address on this Mac, get one with `vercel env pull`. A local test copy isn't the real
  database. The dump is good when it ends with "PostgreSQL database dump complete". If it fails, stop
  before anything else changes.
- **The project's own notes.** Copy its `memory/` folder. The original stays.

## 3. Turn off and move

- **Schedules.** Take out only this project's cron lines. Unload its launch job and move the plist into
  `.sunset/`. Turn a cloud schedule off with `RemoteTrigger`, action `update`, `enabled: false`. Copy each
  exact line or id into the record first.
- **Vercel.** `vercel project pause <project>`.
- **GitHub.** `gh repo archive <owner>/<repo> --yes`.
- **Repo.** If `~/Developer/_archive/<Name>` is taken, stop and say what's there, because `mv` would put the
  repo inside it. Extra checkouts go too: `git worktree move` each one into `_archive/`, `mv` the repo, then
  run `git worktree repair` in its new place.
- **Shortcut.** Take its lines out of `~/.config/zsh/project-shortcuts.zsh`. Leave `~/.zshrc` alone: it holds
  a live key.

A database needs no switching off: Neon sleeps by itself, and Supabase pauses a free project after about a
week without use.

## 4. Record and report

The record goes at the end of the project's note in `~/.claude/projects/-Users-tonycoon/memory/`
(`project_<name_with_underscores>.md`; make one if there isn't one). Set `status: archived` and
`archived: <date>` in its frontmatter, and move its line from `MEMORY.md` to `memory-archive.md`, which
doesn't load in every session. Leave out lines that don't apply:

```markdown
## Sunset (<date>)

- **Why:** <their words>
- **Repo:** `~/Developer/_archive/<Name>`, <all pushed, or what exists only there>
- **Saved in its `.sunset/`:** <database dump, notes, launch jobs>
- **Shortcut:** `<the exact alias line>`
- **Schedules turned off:** <the exact cron line, launch job or schedule id>
- **GitHub:** `<owner>/<repo>`, archived
- **Vercel:** `<project>`, paused
- **Database:** <provider and name>, idle
- **Left to the user:** <loose ends>
- **Where it stood:** <a line or two>
- **To bring it back:** move the repo back, `gh repo unarchive <owner>/<repo>`,
  `vercel project resume <project>`, put the alias and schedules back, then set this note to active and
  return its line to `MEMORY.md`.
```

Tell the user what went where, what didn't work, what you couldn't check, what's left for them, and that
the steps to bring it back are in the record. End with this, filled in, to paste into their other AI apps:

```
I've archived my project "<Name>" as of <date>. Why: <their words>.
Everything is kept but switched off. Treat it as inactive: don't suggest work on it, leave it out of
active-project lists, and mark anything you remember about it as archived.
```
