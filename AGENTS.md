# tony-skills
<!-- verified: 2026-09-05 -->

## What this is

The permanent home for things Tony builds on his workstations and wants to keep. Not just skills: skills, subagents, standalone scripts, machine configs, and implementation specs all belong here. The test is "was this made on one of these Macs and should it survive the machine," not "is it a Claude Code skill."

Two parts, split by how a thing is consumed rather than what it is:

- `plugins/` — a Claude Code plugin marketplace. Things Claude Code installs and runs (skills, subagents), listed in `.claude-plugin/marketplace.json`.
- `tools/` — everything else. Things a human copies, runs, or reads directly: macOS automations, dotfiles, scripts, and specs for code that lives elsewhere. Not installed through Claude Code, not in `marketplace.json`.

When something does not obviously fit either, it goes in `tools/` — do not conclude it belongs outside the repo.

Thirty-four plugin folders covering thirty-five skills, all catalogued in
`.claude-plugin/marketplace.json` (one plugin per skill; `sun` and `sun-v2` each bundle
sunrise + sunset; `records` is a shared component with no skill). The full roster and descriptions
live in `README.md` and the marketplace catalog; the six below predate the
2026-09-01 skills migration and keep their fuller notes here:

- `sun` provides `/sunrise` (bootstrap a project across every layer) and `/sunset` (archive one reversibly). Since Slice B of the 2026-09-04 agent-file flip, `/sunrise` seeds the repo doc kit's Tier 0 (`README.md`, `AGENTS.md` as the instruction body, `CLAUDE.md` as a one-line `@AGENTS.md` stub, `.gitignore`, `.env.example`, `docs/`) and adopts any precon or architect doc staged in `~/Documents` into the new repo's `docs/`; `/sunset` reads and writes no repo instruction file.
- `forge` provides `/forge` (Claude-driven image generation on Fal.ai — the skill writes prompts, runs vision QA, and renders on-brand images through the bundled `assets/forge.py` CLI).
- `wargame` provides `/wargame` (adversarial pre-mortem of any target — new project, existing feature, or planned change; ranked + verified failure modes, kill criteria, plain-language decision questions).
- `signoff` provides `/signoff` (independent adversarial review of freshly built work against its spec doc, ending in a signed verdict plus punch list). The back half of `/wargame`: war game before building, sign-off after.
- `shutdown` provides `/shutdown` (settle up before a Terminal restart or account switch: read-only git report, a self-contained handoff in `~/Documents/handoffs/`, and a memory pointer; `/shutdown all` sweeps this machine's other sessions).
- `arcade` provides `/arcade` (publish, update, list, reorder, feature, and take down pages on the Line 7 Arcade from any repo) and bundles the `arcade-publish` CLI it drives in `plugins/arcade/assets/` (build history: `docs/arcade-skill-build-plan.md`). Writes to live production; delete is gated behind an explicit conversational yes.

Clerk graduated to a full entity on 2026-08-23 and lives in the clerk repo (`tiny-tunnel-dot/clerk`, private).

Tony Tools (`tools/`): anything preserved here that Claude Code does not install — macOS automations, dotfiles, scripts, and implementation specs for code that lives elsewhere. Each is a folder with its own `README.md`. Currently five: `gmail-mcp/` (a multi-account Gmail MCP server; real source, installable), `antigravity-mcp/` (an MCP server wrapping Google Antigravity's `agy` CLI so Claude Code can consult Gemini Pro; real source, installable), `mcp-obsidian-worker/` (spec only — the Worker source is not in this repo and may not exist on disk anywhere), `session-watch/` (two stdlib scripts that read a Claude Code session transcript; `toolwatch.py`'s output can hold private data, `livewatch.py` is the one safe to stream), and `arcade-publish/` (the findings ledger and a pointer README; its code moved to `plugins/arcade/assets/` on 2026-08-12 and the ledger deliberately stayed — the one entry here that is documentation rather than a runnable thing). See `tools/README.md`.

See `README.md` for install and structure.

## Source of truth

Since the 2026-09-01 skills migration, the skill files a session actually runs are the marketplace-installed copies on each machine, not this checkout. This repo is the canonical source; a change made here reaches a running machine only after it lands on `main` AND that machine updates its installed plugin. Do not assume editing this repo changes a running machine's behavior until both happen.

## Invariants

- The repo is PUBLIC (flipped 2026-09-01 after a full scrub audit; record: `docs/evidence/skills-migration/`). Everything committed ships to strangers: no secrets, no credentials, and any new Tony-specific exposure gets a deliberate call, not a default-in.
- Asset references in the SKILL.md files use `${CLAUDE_PLUGIN_ROOT}/assets/...` or `${CLAUDE_PLUGIN_ROOT}/skills/<skill>/assets/...`, matching where the plugin keeps its assets. Do not revert them to absolute `~/.claude/...` paths, which break once the plugin is installed to its cache dir.
- Any skill that brings in a reader — an outside model, or a fresh Claude subagent whose whole job is to read supplied material and report on it — summons `readers` and never carries its own transport: model ids, effort, sandbox, no-web parity, and guards live in readers' `plugins/readers/skills/readers/assets/roster.json` and `contract.md`; a caller passes only the request fields the contract defines, may restate a guard in its mandate, and names ids only as examples. Scrubbers, builders, and other working subagents are not readers.
  Exception: `double-dragon` calls its reviewer dragon directly from its own lane table and carries that reviewer's guards itself. It is light ad hoc work outside the loop, its default reviewer (Gemini Neon medium) is not a readers row, and readers' per-call records would run on every review and recheck (Tony, 2026-11-30: "direct, add the exception line").
- The `sun` plugin bundles both skills because they share the `assets/` folder. Keep them together.
- The `wargame` skill's Opus-or-greater model floor (Step 0) is deliberate — do not remove or soften it, and never let it pin subagents below `opus`. Its anti-theater rule (HIGH-ranked failures must convert to a verified check, named test, or spike) is the skill's whole point; edits that let failures stay as unranked table rows defeat it.
- The `signoff` skill's independence rule is the whole point: the session that wrote the code must never review it, reviewers are always fresh subagents, and they never receive the author's rationale. Its anti-rubber-stamp rule (a clean review must say what it tried to break and failed to break) exists so "looks good" can't masquerade as inspection. It shares wargame's Opus floor. `signoff` is report-only — do not add fixing behavior; the user decides what to repair after seeing the verdict. The two files it does write are records, not repairs: the verdict doc under `docs/reviews/`, and the repo's `REVIEW.md` sheet (created on the first run only on the user's word, appended to only by the second-failure rule); `/recheck` and `/vertical` read `REVIEW.md` and never write it.
- `tools/gmail-mcp/` never contains secrets. The OAuth client and every refresh token live in `~/.gmail-mcp/` at mode 600 on each machine; the nested `.gitignore` blocks credential filenames as a second line of defence. Do not add a `.env`, a sample credentials file with real values, or anything that would make the repo the place tokens live.
- Its scope ceiling is deliberate: `gmail.modify`, never `https://mail.google.com/`. That makes permanent deletion structurally impossible — worst case is Trash, recoverable for 30 days. Do not widen it to add a delete tool.
- The `account` alias is optional only when exactly one account is authorized; with several it is required, so mail cannot go out from the wrong inbox by default. Do not add a "default account" fallback. `send_message` requiring `confirm: true` exists for the same reason.
- The Google Cloud OAuth consent screen must stay on **In production**. On "Testing" Google revokes every refresh token after 7 days, on every machine.
- `tools/antigravity-mcp/` carries three deliberate workarounds for `agy` behaviour, each verified against v1.1.11. Do not "simplify" them away: it always passes `--add-dir <cwd>` because `agy` does not treat its spawn cwd as the workspace and will otherwise answer from nothing; it treats an empty `response` as an error because a fully-denied headless run still reports `status: SUCCESS` after burning the tokens; and it never spawns the child with inherited stdio, because this process's stdin/stdout is the MCP transport. `--mode plan` is not a write guard (tested: it wrote a file), so `skip_permissions` must stay `false` by default — that is the only real guard.
- The `brace-expansion` `overrides` pin clears a high-severity advisory reachable through the `googleapis` tree. Keep it when bumping dependencies; re-check with `npm audit`.

## Workflow

Feature branches plus PRs for ongoing changes. Never push to `main` directly (the initial scaffold commit is the only exception). Merge via the GitHub PR web UI or terminal, never GitHub Desktop.
