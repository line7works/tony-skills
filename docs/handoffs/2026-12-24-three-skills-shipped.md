# Hand-off: the three new skills are shipped (2026-12-24)

Read `AGENTS.md` first. This is the first file in this folder, so it replaces nothing.

## Where it stands

PR #142 (`beb8ff0`) replaced the old build loop with three skills. 18 plugins became 7.

- `/blueprint` 2.0.0 writes one plan, cut into slices.
- `/double-dragon` 2.0.0 builds a slice or a one-off job: a builder, a tester who uses the result, and a reviewer from
  another lab.
- `/vertical` reviews a whole finished build. It lives in the `double-dragon` plugin, because it shares the review script and
  the tester.

All three were tested on real work before they shipped. Nothing is running, and no pull request is waiting.

## Settled by Tony, don't reopen

- `/double-dragon` stays an orchestrator with sub agents. The session never writes the code.
- Every agent is pinned to Opus 5.6 at medium. The outside reviewer is Gemini Neon medium. Codex reviews only when he
  types it.
- The tester stays.
- Reviews go in chat. No verdict files.
- Keep testing light: one quick check that could fail, no grading rounds.

## Next: a small fix to sunrise, waiting on his yes

He asked for sunrise and sunset to be updated after the new skills. He was offered two ways and hasn't picked: this small fix
now (recommended), or a rebuild of both to one page another day. Sunset needs nothing: its steps were run twice on 2026-12-24
and worked.

`plugins/sun/skills/sunrise/SKILL.md` still looks for papers from the retired precon and architect skills. It should pick up
a `/blueprint` plan instead:

- `/blueprint` saves `~/Documents/<topic>-plan.md` when no repo exists yet. Sunrise should move it to
  `docs/plans/<YYYY-MM-DD>-<topic>.md`. The date is in the plan's title line.
- The topic may not match the project's slug, so show what was found and ask which one, as the step does today.
- Places to change, by line on `beb8ff0`: 8 and 11 (description), 128 to 131 (preview), 175 (the `docs/` layout), 177 to 183
  (step 5, the main one), 329 and 330 (summary), 395 and 396 (the `AGENTS.md` template).
- Also: the sunrise sentence in this repo's `AGENTS.md`, and the version in `plugins/sun/.claude-plugin/plugin.json` (1.2.0).

Check it with a made-up plan file and `/sunrise <name> --dry-run`, which stops at the preview. A real sunrise creates a GitHub
repo, a site and a database.

## Watch out

- Plain `/ship` is now Claude Code's own command. It pushes and opens a PR. Never type or suggest it. An old note that says
  `/ship`, `/build`, `/signoff` or `/recheck` means `/double-dragon`.
- After any change to `review.py`, run `python3 plugins/double-dragon/assets/test_review.py` (21 tests). It decides what
  leaves the machine.
- A finding that "a rebuild brings back old content" in a Next.js site can be a local build only. Check how it's hosted before
  calling it real.

## Loose ends, none urgent

- About 60 old branches, here and on GitHub, are fully merged and could be deleted on his word. Three hold one unmerged commit each:
  `readers-astra-no-timeout`, `sun-vault-contract`, `sunrise-terminal-shortcut`.
- `.gitignore` still ignores `.readers/`, which nothing writes anymore.
