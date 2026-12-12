# tony-skills

A Claude Code plugin marketplace: the skills Tony Coon builds and runs on his
own machines, published so anyone can install them.
Eighteen plugins covering nineteen skills — a full build loop (blueprint → build → signoff → recheck, with
/ship to run a whole lap), project lifecycle bootstrapping, image generation,
adversarial reviews, and a handful of workshop utilities — plus a `tools/`
shelf of non-plugin tools and specs.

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
a two-Mac relay protocol, live production endpoints for his sites. The
self-contained ones (`huh`, `blueprint`, `build`) travel well;
`signoff`, `recheck`, and `ship` (which runs both) need
the `readers` plugin installed beside them. Others carry hard-wired paths into
Tony's clone of this repo — `inspect` reads its code book from
`~/Developer/tony-skills/...` at run time, `fb` routes loop notes to a file
there, and a shell-only harness with no plugin cache (Codex) runs `readers`
from the checkout at
`~/Developer/tony-skills/plugins/readers/skills/readers/assets/readers` — so
they, like the machine-wired rest, are best read as reference implementations
you adapt rather than run unmodified.

## The plugins

**The build loop** — a paper-trail-driven construction loop for shipping
features in verified slices. Each station is a skill, composed by name:

- `precon` — harvest a free-flowing idea discussion into a fixed-format scope doc
- `architect` — the drawings step: settle the first user's walkthrough and the one-way doors in one architecture doc (hand-pointed downstream for now)
- `blueprint` — draft a build doc in dependency-ordered, verifiable slices
- `inspect` — adversarial review of a build doc *before* anything is built
- `build` — execute one slice inside strict boundaries; honest stops over fake completeness
- `signoff` — independent adversarial review of the built slice by reviewers who didn't write it
- `recheck` — closed-checklist re-inspection that verifies named fixes and flips the card
- `ship` — one command that runs a slice through the whole loop with a hard lap limit
- `vertical` — the whole-build capstone review once every slice is signed off
- `readers` — the loop's reader component: one cold read on any roster row (a fresh Claude subagent, GPT, Gemini, DeepSeek, or Qwen), read-only against a mandate and documents, output captured verbatim with a sidecar; summoned by the review stations, or typed directly for an ad hoc read
- `handoff` — end-of-slice thread prep: record rulings, write the dated hand-off file under `docs/handoffs/`, hand over the kickoff line
- `fb` — capture feedback notes verbatim
- `huh` — re-explain the pending question in plain language, ending with a recommendation

**Quick work:**

- `double-dragon`: two dragons for ad hoc work outside any build plan. A builder
  subagent builds and fixes, a reviewer model reviews read-only and rechecks, and the
  session only orchestrates; either dragon swaps per run.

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

**Retired** (2026-12-11): `jpb`, `digest`, `wargame`, and `shutdown`, plus
the skills v2 experiment: the `-v2` stations (`precon-v2`, `architect-v2`,
`blueprint-v2`, `inspect-v2`, `build-v2`, `signoff-v2`, `recheck-v2`,
`vertical-v2`, `handoff-v2`, `ship-v2`, `sun-v2`), the `records` engine
they shared, and the v2 `guide-findings` log and tool. They are no longer in
the repo; their history stays in git.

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

## Layout

```
.claude-plugin/marketplace.json   the catalog — 18 entries
plugins/<name>/                   one plugin per skill (sun bundles sunrise+sunset)
  .claude-plugin/plugin.json
  skills/<skill>/SKILL.md         (+ assets/, nested or at plugin root)
docs/                             the loop's paper trail: scope/ plans/ reviews/ architecture/ evidence/ handoffs/
tools/                            the non-plugin shelf
```

The `docs/` folder is the workshop's real paper trail, laid out the way the
repo doc kit says: `docs/scope/` holds what `/precon` writes, `docs/plans/`
what `/blueprint` writes (the build docs `/build`, `/signoff`, and `/recheck`
work from), `docs/reviews/` the verdict docs `/signoff` and `/vertical` write
plus cold reads and raw inspect output, `docs/architecture/` what `/architect`
writes, `docs/evidence/` the requirement maps and other proof a slice leaves
behind, and `docs/handoffs/` the dated hand-off files `/handoff` writes. It ships in the repo on purpose: the loop skills above produced it, so
it doubles as their worked example.

## License

MIT — see [LICENSE](LICENSE).
