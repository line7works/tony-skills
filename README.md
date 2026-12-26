# tony-skills

A Claude Code plugin marketplace: the skills Tony Coon builds and runs on his
own machines, published so anyone can install them.
Seven plugins covering nine skills: three that plan, build and review software,
two that start and retire projects, image generation, and a few workshop
utilities, plus a `tools/` shelf of non-plugin tools and specs.

## Install

Add the marketplace, then install any plugin from it:

```
/plugin marketplace add line7works/tony-skills
/plugin install huh@tony-skills
```

Swap `huh` for any plugin below. Update later with
`/plugin update <name>@tony-skills`.

**Fair warning:** these are personal, working skills, shared as-is. Several are
wired to Tony's own setup — absolute paths under `~/Developer`, machine names,
a two-Mac relay protocol, live production endpoints for his sites. `huh` and
`blueprint` travel well. `double-dragon` and `vertical` need a reviewer from
another lab on your machine: Google's `agy` command by default, or OpenAI's
`codex` if you ask for it. The machine-wired rest are best read as reference
implementations you adapt rather than run unmodified.

## The plugins

**Planning, building and reviewing:**

- `blueprint`: `/blueprint` turns an idea or a discussion into one plan, cut into
  slices, that a fresh session can build from.
- `double-dragon`: two skills that share their helpers.
  - `/double-dragon` builds one slice, or a one-off job. A builder builds it, a
    tester uses the result, and a reviewer from another lab reads the code. The
    session runs the job, gets the real faults fixed and reports.
  - `/vertical` is the final review of a whole finished build. A tester,
    inspectors and the other lab's reviewer look for what breaks where the
    slices meet. It reports in chat and fixes nothing.

**Helper:**

- `huh`: `/huh` answers everything in your message in very simple words, wherever you
  type it, with a recommendation when there's a choice to make.

**Project lifecycle:**

- `sun` — `/sunrise` bootstraps a new project across every layer (repo, GitHub,
  Vercel, database, memory) and proves it live; `/sunset`
  archives one reversibly. One plugin, shared assets.

**Making things:**

- `forge` — Claude-driven image generation on Fal.ai: the skill writes prompts,
  runs vision QA, and renders on-brand images through a bundled
  dependency-free Python CLI. Model-agnostic, cost-capped, manifest-audited.
- `print-tune` — collaborative per-setting print tuning for the Bambu H2C,
  driven by a sourced setting playbook.
- `arcade` — publish, update, reorder, and take down pages on the Line 7
  Arcade (Tony's live site) via the bundled `arcade-publish` CLI.

**Retired.** These are no longer in the repo; their history stays in git.

- 2026-12-24: the old build loop. `precon`, `architect`, `inspect`, `build`,
  `ship`, `signoff`, `recheck`, `handoff`, `readers`, `fb` and the first
  `vertical` plugin gave way to the three skills above.
- 2026-12-11: `jpb`, `digest`, `wargame`, and `shutdown`, plus the skills v2
  experiment: the `-v2` stations (`precon-v2`, `architect-v2`, `blueprint-v2`,
  `inspect-v2`, `build-v2`, `signoff-v2`, `recheck-v2`, `vertical-v2`,
  `handoff-v2`, `ship-v2`, `sun-v2`), the `records` engine they shared, and the
  v2 `guide-findings` log and tool.

## Tony Tools (`tools/`)

Things a human copies, runs, or reads directly — not installed through Claude
Code:

- **`gmail-mcp/`** — a multi-account Gmail MCP server (real, installable).
  Deliberate ceilings: `gmail.modify` scope only (no permanent delete),
  required account aliases, confirm-gated sends. Credentials live outside the
  repo, always.
- **`antigravity-mcp/`** — an MCP server wrapping Google Antigravity's `agy`
  CLI so Claude Code can consult Gemini (real, installable), with documented
  workarounds for verified `agy` behaviors.
- **`session-watch/`** — two stdlib scripts that read a Claude Code session
  transcript: an after-the-fact summary (local use only) and a sanitized live
  feed of tool calls for a Monitor.
- **`mcp-obsidian-worker/`** — implementation spec for a Cloudflare Worker
  exposing an Obsidian vault over MCP (spec only; the source lives elsewhere).
- **`arcade-publish/`** — the findings ledger from the arcade CLI's build; the
  CLI itself ships inside `plugins/arcade/assets/`.
- **`double-dragon-1.3.2-OB-1/`** — a saved copy of Double Dragon 1.3.2 as OpenBot
  last ran it, before the 2.0.0 rebuild. The current one is in
  `plugins/double-dragon/`.

## Layout

```
.claude-plugin/marketplace.json   the catalog — 7 entries
plugins/<name>/                   one plugin per skill (sun and double-dragon each hold two)
  .claude-plugin/plugin.json
  skills/<skill>/SKILL.md         (+ agents/ and assets/ where a skill needs them)
docs/                             the workshop's paper trail
tools/                            the non-plugin shelf
```

`docs/plans/` is where `/blueprint` saves a plan. The rest of `docs/` (`scope/`,
`reviews/`, `evidence/` and the older flat files) is the record the retired build
loop left behind, kept as history. `REVIEW.md` holds this repo's own review
rules; the reviewer from the other lab gets a copy of it with every change.

## License

MIT — see [LICENSE](LICENSE).
