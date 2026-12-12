---
name: sunset
description: >-
  Archive ("sunset") a project Tony has abandoned, across every layer at once:
  archive both its CLI/Claude-Code memory stores, cancel any scheduled agents
  or crons tied to it, move the local repo to ~/Developer/_archive, archive the
  GitHub repo, pause the Vercel project, and back up + idle its database
  (Neon / Supabase). Ends by generating a copy-paste handoff prompt that tells
  a browser/app LLM the project is now archived. Use when Tony wants to retire,
  shelve, mothball, archive, wind down, or "sunset" a project he will no longer
  work on. ALWAYS previews every change first and asks for a one-line reason
  before executing. Never deletes anything; every step is reversible.
---

# Sunset a project

Retire an abandoned project cleanly and reversibly. Sunsetting means Tony is
done with it and wants it out of his active view, so the default is a FULL
sunset across every layer. Nothing is ever deleted; everything moves to an
archive location, a paused state, a cancelled state, or is backed up, and can
be revived.

## Invocation

- `/sunset <project>` — full sunset (all layers below).
- `/sunset <project> --dry-run` — run Phase 0 only (resolve + preview), then stop.
- `/sunset <project> --keep-local` — skip moving the local repo.
- `/sunset <project> --keep-github` — skip archiving the GitHub repo.
- `/sunset <project> --keep-vercel` — skip pausing the Vercel project.
- `/sunset <project> --keep-db` — skip the database backup/idle step.

If no project name is given, ask which one.

## Where a project lives (the layers)

| Layer | Location | Sunset action |
|---|---|---|
| CLI memory (home summary) | `~/.claude/projects/-Users-tonycoon/memory/project_<slug_>.md` (+ `MEMORY.md` line) | mark `status: archived`, de-index, append the `## Sunset (<date>)` record |
| CLI memory (project's own store) | `~/.claude/projects/*<Name>*/memory/` | archive contents into `_archive/<Name>/.claude-memory/` |
| Scheduled agents / crons | `/schedule` routines, `crontab -l`, `~/Library/LaunchAgents` | cancel/disable anything tied to the project |
| Local repo | `~/Developer/<Name>` | move to `~/Developer/_archive/<Name>` |
| Terminal shortcut | `alias` line in `~/.config/zsh/project-shortcuts.zsh` | remove the line (repo move leaves it dangling) |
| GitHub repo | remote of the local repo | archive (read-only) |
| Vercel project | linked via `<repo>/.vercel/project.json`, or matched by name | pause (production blocked, reversible) |
| Database | connection string in the repo env (Neon / Supabase / other) | back up, then idle/pause. NEVER drop. |

Names differ per layer (Vercel `project-knight`, repo `Project-Knight`, memory
`project_knight.md`). Resolve them in Phase 0 and confirm before acting.

## Core principles

- **Never delete.** Only move, flag, archive, pause, back up, or cancel. The database especially is never dropped.
- **Preview before executing.** Always show the full "what will change and where" table and wait for an explicit go.
- **Ask for the reason.** Always prompt Tony for a one-line "why" and use his words in the home note's `## Sunset (<date>)` section and the handoff prompt.
- **Kill active automation.** Scheduled agents and crons keep firing after everything else is archived; cancel them.
- **Capture knowledge before it strands.** The project's own CLI memory store gets orphaned when the repo moves; copy it into the moved repo right after the move (Phase 3), never before, so nothing pre-creates the archive path.
- **Protect the data.** The repo is in git; the database is not. Always back the database up before idling it.
- **Protect the code.** Never move or archive a repo with uncommitted or unpushed work without surfacing it first.

---

## Phase 0 — Resolve and preflight (always, even on --dry-run)

0. **Play the sunset cue** (cosmetic, non-blocking, best-effort): the moment a sunset begins, fire the sound and a compact terminal stamp. Run both, ignore any failure, and never let this block or fail the flow:
   - `afplay ${CLAUDE_PLUGIN_ROOT}/assets/set.wav >/dev/null 2>&1 &`
   - `python3 ${CLAUDE_PLUGIN_ROOT}/assets/sun_bar.py set`
   - Use the 1-line `sun_bar.py` stamp so it renders above Claude Code's output fold (taller scenes get collapsed; in-place animation gets captured as raw escape codes). A richer browser animation exists (`open "file://${CLAUDE_PLUGIN_ROOT}/assets/sun.html#set"`) but it pops a window, so use it only if Tony asks. If `afplay`/`python3` are unavailable, skip silently. (The matching `rise` cue belongs to the sunrise skill.)

1. **Resolve the project across all layers.** Match case/hyphen/underscore variants.
   - CLI memory (home): `ls ~/.claude/projects/-Users-tonycoon/memory/*<slug>*.md` and grep that store's `MEMORY.md`.
   - CLI memory (project's own store): `ls -d ~/.claude/projects/*<Name>*/memory/ 2>/dev/null` and count its `.md` files. This per-directory store is what gets stranded on the repo move.
   - Scheduled agents / crons: enumerate `/schedule` routines (CronList), `crontab -l 2>/dev/null`, and `ls ~/Library/LaunchAgents`. Flag any whose prompt/command/path references `<Name>`, `<slug>`, or the repo path.
   - Local repo: `ls -d ~/Developer/*<Name>*/`
   - Terminal shortcut: `grep -n "cd ~/Developer/<Name>\"" ~/.config/zsh/project-shortcuts.zsh` — match on the `cd` target, not the shortcut name, since the shortcut rarely resembles the repo name (`haul` → `RJ-Hauler`). More than one line can point at the same repo (`pourguys` and `pour` both point at `Pour-Guys`); take them all. No file or no match means skip.
   - GitHub remote: `git -C <repo> remote get-url origin` (parse to `owner/repo`).
   - Vercel: read `<repo>/.vercel/project.json` for `projectId` + `orgId` (teamId); else match the name via the Vercel MCP `list_projects`. No match means not on Vercel; skip.
   - Database: grep the repo env (`.env`, `.env.local`, `.vercel/.env*`, or `vercel env pull`) for `DATABASE_URL` / `POSTGRES_URL` / `NEON_*` / `SUPABASE_*`. Identify the provider from the host (`*.neon.tech` = Neon, `*.supabase.co` / `*.pooler.supabase.com` = Supabase, else note the host and ask). **Capture the connection string now** for the backup step. None found means skip.
   - Loose ends (surface only, never auto-acted): scan the repo for non-Vercel hosting (`wrangler.toml`/`wrangler.jsonc` = Cloudflare, `netlify.toml` = Netlify, `fly.toml` = Fly, `render.yaml` = Render) and any external tracker. Collect into one line for the preview.
   - Note any layer where nothing is found; that layer is skipped. The one exception is the home note: it holds the Sunset record, so it is never skipped for absence. When no home note is found (a project sunrised on the other Mac, or one that predates sunrise), Phase 1 creates one.

2. **Git safety check** (whenever a local repo was found, `--keep-local` or not: under `--keep-local` nothing moves, but Tony still sees what is unsaved before GitHub goes read-only):
   - `git -C <repo> status --porcelain` for uncommitted changes.
   - `git -C <repo> log --branches --not --remotes --oneline` for unpushed commits. Skip this one when `git -C <repo> remote` is empty: there is nothing to push to, so report the repo as "local only, no remote" and check uncommitted changes only.
   - If either is non-empty, STOP and tell Tony exactly what is unsaved. Offer to save it on a local branch, never on the default branch (main, or master in older repos): when unpushed commits or uncommitted work sit on the default branch, `git -C <repo> switch -c sunset/save-<today>` from where it is (on a detached HEAD, create the branch at HEAD), which carries the unpushed commits onto the branch; then commit any uncommitted work there. Local main is left as it is. Pushing that branch, opening a PR, or merging happens only on Tony's word ("PR", "merge"), under his normal git gates. Sunset never pushes to main. Proceed once the work is committed on a branch (pushed through his gates only if he chooses), or he explicitly says to archive it as-is. The archived local repo keeps the branch either way, so nothing is lost.

3. **Ask for the one-line reason.** Prompt: "One line: why are you sunsetting <project>?" Wait for his answer.

4. **Print the preflight table and STOP for confirmation.** Show every concrete action, for example:

   ```
   SUNSET PREVIEW — <project>      reason: "<Tony's reason>"
   ─────────────────────────────────────────────────────────
   Memory    flip  home note project_<slug_>.md  status: archived + de-index;
                   append the ## Sunset (<date>) record
                   (no home note found: "create" in place of "flip", and say so)
             archive  project store (M notes)  ->  _archive/<Name>/.claude-memory/
   Schedules cancel  <list of routines/crons tied to the project>   (none = skip)
   Repo      move  ~/Developer/<Name>  ->  ~/Developer/_archive/<Name>   (git: clean + pushed / local only, no remote / saved on local branch <branch> / as-is by your word)
   Shortcut  remove  alias <shortcut>  from ~/.config/zsh/project-shortcuts.zsh
   GitHub    tag sunset-<date> and push the tag (optional; say skip to drop it)
             archive  <owner>/<repo>  (read-only)
   Vercel    pause    <project>  (production blocked; reversible)
   Database  backup   <provider> -> _archive/<Name>/db-backup-<date>.sql, then idle (never drop)
   Loose end surfaced only (you decide): <non-Vercel hosting / other trackers, or "none">
   Output    handoff prompt to paste into a browser/app LLM
   ─────────────────────────────────────────────────────────
   Nothing is deleted. Reply "go" to execute, or tell me what to change.
   ```

   If `--dry-run`, stop here. Otherwise wait for an explicit "go" before Phase 1.

---

## Phase 1 — CLI / Claude Code memory (two stores)

Claude Code memory is per launch-directory, so a sunset project has up to two stores.

1. **Home summary note** (`~/.claude/projects/-Users-tonycoon/memory/project_<slug_>.md`): set frontmatter `status: archived`, add `archived: <today>`, keep the file, and move its bullet in that store's `MEMORY.md` under an `## Archived` heading (create it if missing). Then append the `## Sunset (<today>)` section to the end of the note (template at the bottom), with Tony's reason in his words. Later phases record what they did in this section; it is the sunset's one record. When Phase 0 found no home note, create a minimal one first: memory frontmatter with `name: <slug>`, a one-line `description` marking it archived, `metadata: { type: project }`, `status: archived` and `archived: <today>`; a one-line body naming the project; and a line for it under `## Archived` in that store's `MEMORY.md` (create the heading if missing). Then append the same `## Sunset (<today>)` record.
2. **The project's own store** (`~/.claude/projects/*<Name>*/memory/`): Claude Code keys it to the launch directory, so it is orphaned the moment `~/Developer/<Name>` moves. Nothing is copied here. The copy happens in Phase 3, after the repo has moved, into the moved repo at `~/Developer/_archive/<Name>/.claude-memory/`, so that no step creates `~/Developer/_archive/<Name>` before the repo arrives (a pre-made archive folder turned Phase 3's `mv` into a nest on 2026-09-05). Under `--keep-local` the repo stays where it is, the store is not orphaned, and no copy is made anywhere.

## Phase 2 — Scheduled agents and crons (cancel)

Active automation is the one leftover that keeps firing after everything else is archived, so cancel anything tied to the project.

1. From the Phase 0 scan, take the flagged entries (routines, crontab lines, launchd agents) that reference the project.
2. On "go," cancel/disable each: `CronDelete` (or the `/schedule` delete path) for Claude Code routines; remove or comment out the crontab line; unload the launchd agent. 
3. Record exactly what was cancelled in the home note's `## Sunset (<today>)` section so it can be recreated if revived.
4. If the scheduling tools are unavailable in this session, surface the findings and ask Tony to cancel them manually.

## Phase 3 — Local repo (skip if --keep-local)

Only after the Phase 0 git safety check passed. Order is the whole fix here: the repo moves first, as a rename of a path that does not exist yet, and only afterwards does anything create files under it. `mv` onto an existing directory moves the source inside it instead of renaming, which is how the 2026-09-05 live run ended at `~/Developer/_archive/<Name>/<Name>/`.
1. `mkdir -p ~/Developer/_archive`
2. **Guard.** If `~/Developer/_archive/<Name>` already exists (`ls -lad ~/Developer/_archive/<Name>` succeeds: a prior sunset of the same name, or a name collision), STOP and report exactly what is there (the `ls -la` of it); never `mv` onto an existing path.
3. `mv ~/Developer/<Name> ~/Developer/_archive/<Name>`
4. Now preserve the project's own memory store (Phase 1 step 2 explained why), copying into the moved repo:
   - `mkdir -p ~/Developer/_archive/<Name>/.claude-memory`
   - `cp -R ~/.claude/projects/*<Name>*/memory/. ~/Developer/_archive/<Name>/.claude-memory/`
   - Confirm the copy, record the source path and file count in the home note's Sunset section. Leave the original in place (a harmless orphan once the repo path changes); do not delete it. If no project store exists, record "none" there.

### Terminal shortcut

The repo move leaves the shortcut pointing at nothing, and a dead shortcut is
invisible until Tony types it months later. Two of them (`helix`, `guess`)
survived past sunsets that way and were only found during the 2026-08-16
migration — which is why this step exists.

5. Record the exact line(s) from Phase 0 in the home note's Sunset section **before** removing them, so a revive can restore them verbatim.
6. Remove each matched line from `~/.config/zsh/project-shortcuts.zsh`. Never touch `~/.zshrc` — it holds PATH exports and a live API key.
7. Verify: `zsh -ic 'type -a <shortcut>'` comes back empty in a fresh shell. It will still work in any shell Tony already has open until he reloads; that is expected, and harmless since it now points at a moved directory.
8. If the file does not exist, you are on an unmigrated machine — note it and skip, do not create the file.

## Phase 4 — GitHub (skip if --keep-github)

Order matters: any push (a branch Tony cleared through his gates, the tag below) goes BEFORE archiving, because an archived repo is read-only and rejects pushes.
1. Optional final marker, pushed only when the preview showed it and Tony said go without skipping it (run before GitHub archive; after Phase 3, `<repo path>` is the archived location `~/Developer/_archive/<Name>`, or `~/Developer/<Name>` under `--keep-local`). Tag the remote's last pushed commit on the default branch, never local HEAD, so the tag push publishes nothing new: resolve `<default>` with `git -C <repo path> symbolic-ref --short refs/remotes/origin/HEAD` (gives `origin/<default>`; else `gh repo view <owner>/<repo> --json defaultBranchRef`), then `git -C <repo path> tag sunset-<date> origin/<default> && git -C <repo path> push origin sunset-<date>`.
2. `gh repo archive <owner>/<repo> --yes`

## Phase 5 — Vercel (skip if --keep-vercel)

Pause, never delete. Pausing blocks the production deployment and stops auto-assigning custom domains. Reversible with unpause; keeps env vars, domains, and deploy history.

1. Get `projectId` + `orgId` (team id) from `<repo>/.vercel/project.json`, or via the Vercel MCP `list_projects` if the file is absent.
2. Pause via the REST API, as ONE command line (the Bash tool starts a fresh shell per call, so a variable set in one call is gone in the next). The token is `$VERCEL_TOKEN` when it is set, else key `token` of the logged-in CLI's credentials file (JSON):
   `T="${VERCEL_TOKEN:-$(jq -r '.token // empty' "$HOME/Library/Application Support/com.vercel.cli/auth.json" 2>/dev/null)}"; if [ -z "$T" ]; then if command -v jq >/dev/null; then echo "no Vercel token in either source"; else echo "jq not installed; cannot read the credentials file"; fi; else curl -sS -o /dev/null -w '%{http_code}\n' -X POST "https://api.vercel.com/v1/projects/<projectId>/pause?teamId=<orgId>" -H "Authorization: Bearer $T"; fi; unset T`
   Expect `200`. The token is a credential: it exists only in that variable, only for the `Authorization` header, and the line unsets it at the end; never echo or print it, never run the `jq` read on its own "to check", never add `-v`, `--trace`, or `set -x`, and never write it into the home note or any file. A `401` or `403` means the stored token is expired or wrong: do not debug the token, go to step 3.
3. If both sources came up empty (the line printed `no Vercel token in either source`: `$VERCEL_TOKEN` unset and the credentials file missing or without a `token` key), or it printed `jq not installed` (the read needs `jq`; say so to Tony), or the pause returned anything but `200`, do not guess: print the ready-to-run curl plus the dashboard path (Project → Settings → Pause Project) and ask Tony to run it with `!` or click it.

## Phase 6 — Database (skip if --keep-db)

The database is the only layer whose data is NOT in git, and abandoned free-tier projects can eventually be reclaimed by the provider. So "archive" here means keep a copy and idle it. **NEVER drop or delete a database during sunset.**

1. Use the connection string captured in Phase 0.
2. **Back it up first, while it is still reachable** (before any pause). `mkdir -p ~/Developer/_archive/<Name>` first (a no-op after Phase 3; under `--keep-local`, where Phase 3 was skipped, this is what creates the folder, and a later full sunset of the same name will then hit Phase 3's guard and report the backup sitting there), then:
   `pg_dump "<direct/non-pooled connection string>" > ~/Developer/_archive/<Name>/db-backup-<today>.sql`
   Confirm the file is non-empty. If `pg_dump` is unavailable or the dump fails, STOP and tell Tony rather than skipping the backup silently.
3. **Idle the compute, never the data:** Neon auto-suspends when idle (optionally suspend now); Supabase pause from the dashboard (or it auto-pauses after ~1 week idle); other providers, note and let Tony idle.
4. **Never** run `DROP`, delete the database, or remove the integration resource during sunset.

## Phase 7 — Closeout

1. Print a summary of what changed, then the revive recipe:

   ```
   SUNSET COMPLETE — <project>
     Memory    -> home note archived + de-indexed, Sunset record appended;
                  project store -> _archive/<Name>/.claude-memory/
                  (under --keep-local: project store left in place, repo kept local)
     Schedules -> cancelled: <list, or none>
     Repo      -> ~/Developer/_archive/<Name>
     Shortcut  -> `<shortcut>` removed (line saved in the home note's Sunset record)
     GitHub    -> archived (read-only)
     Vercel    -> paused (production blocked)
     Database  -> backed up to _archive/<Name>/db-backup-<date>.sql; idled (not dropped)
     Loose ends (you handle): <non-Vercel hosting / other trackers, or none>

   To revive: set the home note's status to active and move its MEMORY.md line
   back to the active list, move the repo back to ~/Developer/,
   `gh repo unarchive <owner>/<repo>`, unpause Vercel
   (`POST /v1/projects/<projectId>/unpause`), restore/unsuspend the database,
   and recreate the cancelled schedules.
   ```

2. **Generate the browser/app LLM handoff prompt.** Sunsetting in Claude Code does not inform Tony's other LLM surfaces (claude.ai web, the desktop app, ChatGPT, Codex). Fill in the variables and print this in a fenced block for Tony to copy-paste:

   ```
   Heads up: I have sunset (archived) my project "<Project Name>" as of <today>.
   Reason: <Tony's reason>.

   It is now retired across all my systems:
   - Local repo: ~/Developer/_archive/<Name>
   - GitHub: archived (read-only)
   - Vercel: paused
   - Database: backed up and idled (not deleted)
   - Scheduled agents/crons: cancelled

   Going forward, treat "<Project Name>" as inactive: do not suggest new work on
   it, do not include it in active-project lists, and if you keep any project
   context or memory about it, mark it archived. If you have a saved Project or
   space for it, archive that too. Acknowledge and update accordingly.
   ```

---

## Sunset record template (appended to the home note `project_<slug_>.md`)

```markdown
## Sunset (<today>)

- **Reason:** <Tony's one-line reason>

### Where everything went
- CLI memory (home note): this note (status: archived), moved under `## Archived` in `MEMORY.md`
- CLI memory (project store): copied to `_archive/<Name>/.claude-memory/` (M notes, from `<source path>`); under `--keep-local`: left in place at `<source path>` because the repo was kept local
- Scheduled agents/crons: cancelled -> <list, or none>
- Local repo: `~/Developer/_archive/<Name>`
- Terminal shortcut: removed from `~/.config/zsh/project-shortcuts.zsh` — restore with `<the exact alias line(s), verbatim>`
- GitHub: `<owner>/<repo>` archived (read-only)
- Vercel: `<project>` paused (production blocked)
- Database: `<provider>` backed up to `_archive/<Name>/db-backup-<date>.sql`; idled (not dropped)
- Loose ends surfaced for manual handling: <list, or none>

### Final state at sunset
<one or two lines on where the project stood when retired>

### To revive
Flip this note's status to `active` and move its `MEMORY.md` line back to the
active list, move the repo back to `~/Developer/`, re-add the alias line above to
`~/.config/zsh/project-shortcuts.zsh`, `gh repo unarchive <owner>/<repo>`,
unpause Vercel, restore/unsuspend the database, and recreate the cancelled
schedules.
```
