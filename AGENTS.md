# tony-skills
<!-- verified: 2026-12-24 -->

## What this is

The permanent home for things Tony builds on his workstations and wants to keep. Not just skills: skills, subagents, standalone scripts, machine configs, and implementation specs all belong here. The test is "was this made on one of these Macs and should it survive the machine," not "is it a Claude Code skill."

Two parts, split by how a thing is consumed rather than what it is:

- `plugins/` — a Claude Code plugin marketplace. Things Claude Code installs and runs (skills, subagents), listed in `.claude-plugin/marketplace.json`.
- `tools/` — everything else. Things a human copies, runs, or reads directly: macOS automations, dotfiles, scripts, and specs for code that lives elsewhere. Not installed through Claude Code, not in `marketplace.json`.

When something does not obviously fit either, it goes in `tools/` — do not conclude it belongs outside the repo.

Seven plugin folders covering nine skills, all catalogued in
`.claude-plugin/marketplace.json` (one plugin per skill, except `sun`, which
holds sunrise + sunset, and `double-dragon`, which holds double-dragon +
vertical). The full roster and descriptions live in `README.md` and the
marketplace catalog; these keep fuller notes here:

- `sun` provides `/sunrise` (start a project across every layer) and `/sunset` (archive one so it can come back). Both begin with `assets/look.py`, which only reads: it shows what's taken, where a project lives and what's unsaved. `/sunrise` writes a new repo's `README.md`, `AGENTS.md`, one-line `CLAUDE.md`, `.gitignore`, `.env.example` and `docs/`, moves in a `/blueprint` plan from `~/Documents`, and for a Supabase database adds a checked-in `.mcp.json` whose server name comes from the global rules.
- `forge` provides `/forge` (Claude-driven image generation on Fal.ai — the skill writes prompts, runs vision QA, and renders on-brand images through the bundled `assets/forge.py` CLI).
- `blueprint` provides `/blueprint` (one build plan, cut into slices), and `double-dragon` provides `/double-dragon` (builds a slice or a one-off job, then tests and reviews it) and `/vertical` (the final review of a whole finished build). On 2026-12-24 these replaced the old build loop: precon, architect, inspect, build, ship, signoff, recheck, handoff, readers, fb and the first vertical plugin. Their records stay in `docs/` as history. What real runs taught about the three, and what's proposed: `docs/build-skills-findings.md`. Read it before changing one, and add to it after a run.
- `arcade` provides `/arcade` (publish, update, list, reorder, feature, and take down pages on the Line 7 Arcade from any repo) and bundles the `arcade-publish` CLI it drives in `plugins/arcade/assets/` (build history: `docs/arcade-skill-build-plan.md`). Writes to live production; delete is gated behind an explicit conversational yes.

Clerk graduated to a full entity on 2026-08-23 and lives in the clerk repo (`tiny-tunnel-dot/clerk`, private).

Tony Tools (`tools/`): anything preserved here that Claude Code does not install — macOS automations, dotfiles, scripts, and implementation specs for code that lives elsewhere. Each is a folder with its own `README.md`. Currently six: `gmail-mcp/` (a multi-account Gmail MCP server; real source, installable), `antigravity-mcp/` (an MCP server wrapping Google Antigravity's `agy` CLI so Claude Code can consult Gemini Pro; real source, installable), `mcp-obsidian-worker/` (spec only — the Worker source is not in this repo and may not exist on disk anywhere), `session-watch/` (two stdlib scripts that read a Claude Code session transcript; `toolwatch.py`'s output can hold private data, `livewatch.py` is the one safe to stream), `arcade-publish/` (the findings ledger and a pointer README; its code moved to `plugins/arcade/assets/` on 2026-08-12 and the ledger deliberately stayed — the one entry here that is documentation rather than a runnable thing), and `double-dragon-1.3.2-OB-1/` (Double Dragon 1.3.2 as OpenBot last ran it, saved 2026-12-25; don't edit its `plugin/` or list it in the marketplace, because it's the record to compare 2.0.0 against: save a changed copy as OB-2. `OB-DRAGON-FIX-LOG.md` there holds the open fixes). See `tools/README.md`.

See `README.md` for install and structure.

## Source of truth

Since the 2026-09-01 skills migration, the skill files a session actually runs are the marketplace-installed copies on each machine, not this checkout. This repo is the canonical source; a change made here reaches a running machine only after it lands on `main` AND that machine updates its installed plugin. Do not assume editing this repo changes a running machine's behavior until both happen.

## Invariants

- The repo is PUBLIC (flipped 2026-09-01 after a full scrub audit; record: `docs/evidence/skills-migration/`). Everything committed ships to strangers: no secrets, no credentials, and any new Tony-specific exposure gets a deliberate call, not a default-in.
- Asset references in the SKILL.md files use `${CLAUDE_PLUGIN_ROOT}/assets/...` or `${CLAUDE_PLUGIN_ROOT}/skills/<skill>/assets/...`, matching where the plugin keeps its assets. Do not revert them to absolute `~/.claude/...` paths, which break once the plugin is installed to its cache dir.
- The `sun` plugin bundles both skills because they share the `assets/` folder. Keep them together. The same goes for `double-dragon` and `vertical`, which share `assets/review.py` and the tester.
- `sun` writes nothing to Notion or the Obsidian vault, because a project's material lives in its repo (Tony, 2026-12-24). Test `assets/look.py` with `python3 plugins/sun/assets/test_look.py`. Don't add an `evals/` folder to either skill: run for real, a sunrise case creates a GitHub repo, a site and a database.
- In `double-dragon` and `vertical`, whoever judges the work had no part in building it. The tester, the inspectors and the outside reviewer are always fresh, and they're never told how the work was built or what an earlier review found, because then they'd look for what they expect.
- The session orchestrates and never writes the code. The separate builder is the point of `/double-dragon`; don't fold it into the session. `/vertical` reports and never fixes; the user picks what gets fixed.
- Every agent in `plugins/double-dragon/agents/` pins its own model and effort (Opus 5.6, medium), because an agent launched without an effort copies the session's. The outside reviewer's model sits at the top of `assets/review.py`: Gemini Neon medium by default, Codex only when the user types it (Tony, 2026-12-24).
- Code leaves the machine for an outside reviewer only through `assets/review.py`. It sends a masked copy of the change and the files named, never the checkout. Test it with `python3 plugins/double-dragon/assets/test_review.py`, and the sound hook with `sh plugins/double-dragon/hooks/test-summon-hook.sh`.
- `tools/gmail-mcp/` never contains secrets. The OAuth client and every refresh token live in `~/.gmail-mcp/` at mode 600 on each machine; the nested `.gitignore` blocks credential filenames as a second line of defence. Do not add a `.env`, a sample credentials file with real values, or anything that would make the repo the place tokens live.
- Its scope ceiling is deliberate: `gmail.modify`, never `https://mail.google.com/`. That makes permanent deletion structurally impossible — worst case is Trash, recoverable for 30 days. Do not widen it to add a delete tool.
- The `account` alias is optional only when exactly one account is authorized; with several it is required, so mail cannot go out from the wrong inbox by default. Do not add a "default account" fallback. `send_message` requiring `confirm: true` exists for the same reason.
- The Google Cloud OAuth consent screen must stay on **In production**. On "Testing" Google revokes every refresh token after 7 days, on every machine.
- `tools/antigravity-mcp/` carries three deliberate workarounds for `agy` behaviour, each verified against v1.1.11. Do not "simplify" them away: it always passes `--add-dir <cwd>` because `agy` does not treat its spawn cwd as the workspace and will otherwise answer from nothing; it treats an empty `response` as an error because a fully-denied headless run still reports `status: SUCCESS` after burning the tokens; and it never spawns the child with inherited stdio, because this process's stdin/stdout is the MCP transport. `--mode plan` is not a write guard (tested: it wrote a file), so `skip_permissions` must stay `false` by default — that is the only real guard.
- The `brace-expansion` `overrides` pin clears a high-severity advisory reachable through the `googleapis` tree. Keep it when bumping dependencies; re-check with `npm audit`.

## Workflow

Feature branches plus PRs for ongoing changes. Never push to `main` directly (the initial scaffold commit is the only exception). Merge with a merge commit from the terminal or OpenBot, never GitHub Desktop.
