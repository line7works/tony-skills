# Double Dragon 1.3.2 OB-1

**A saved copy, not the current skill.** This is Double Dragon as OpenBot last ran it. "OB" stands for OpenBot, and OB-1 is
the first version saved from there. The current skill is 2.0.0 or later, in `plugins/double-dragon/`.

## Where it came from

- It's a copy of `plugins/double-dragon/` at commit `4f8fefc` (version 1.3.2, merged 2026-12-21 in PR #141).
- OpenBot's agents used it from 2026-12-21 until 2026-12-24, when 2.0.0 was installed. Before that they ran 1.3.1, which is
  the same skill with Opus 5.5 as the builder.
- The files in `plugin/` match both that commit and the copy OpenBot had installed. OpenBot never had its own edits: terminal
  sessions could run the same 1.3.2.
- Saved 2026-12-25 at Tony's word, because the skill was rebuilt in 2.0.0 and he wants to keep both for a while.

## How it differs from 2.0.0

| | 1.3.2 OB-1 | 2.0.0 |
|---|---|---|
| Who works | A builder and a reviewer | A builder, a tester who uses the result, and a reviewer |
| Builder | Opus 5.6, medium, set at launch | Opus 5.6, medium, set in its own agent file |
| Reviewer | Gemini Neon, medium, called directly | Gemini Neon, medium, called through `assets/review.py` |
| Meant for | One-off jobs outside a build plan | One-off jobs and slices of a plan |
| Skill file | 270 lines | 47 lines |
| `/vertical` | Not included | Included |

The skill text here names `/ship`, `/build`, `/signoff` and `/readers`. Those skills were retired on 2026-12-24.

## Using it

Nothing installs this copy. It isn't in `.claude-plugin/marketplace.json`, and an update won't bring it back.

To run it in one terminal session, from the root of this repo:

```
claude --plugin-dir tools/double-dragon-1.3.2-OB-1/plugin
```

It needs the `antigravity` MCP server (`tools/antigravity-mcp/`) for the reviewer. It has the same name as the current skill, so
check the version in its first line: it should say `Double Dragon 1.3.2`.

## What to fix next

`OB-DRAGON-FIX-LOG.md` lists what went wrong in OpenBot's runs, what to fix in OB-2, and the numbers to compare with 2.0.0.

## Keeping it

Leave `plugin/` as it is, including the `1.3.2` in its `plugin.json`. A changed copy is a new version: save it beside this one
as OB-2.
