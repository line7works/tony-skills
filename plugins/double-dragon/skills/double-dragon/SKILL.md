---
name: double-dragon
description: >-
  Gets work built and proven with two dragons: a builder, and a reviewer from another lab that tries
  to break it, while this session runs the job. Use when the user types /double-dragon, says to use
  Double Dragon or the dragons, or asks to build a slice of a plan ("build slice A", "build the next
  slice"). Also for a one-off fix, small feature, clean-up or docs change they want built and
  reviewed in one go. Not for writing a plan (/blueprint) or for the final review of a whole finished
  build (/vertical).
argument-hint: "<slice or task> [builder <model> <effort>] [reviewer codex]"
---

# Double Dragon

One dragon builds, a second from another lab tries to break it, and you run the job. You don't write
the code, because you're the one who judges it.

**Build.** Launch `double-dragon:builder`, one for each piece that shares no files with the rest. Its
file sets the model and effort, so pass neither unless the user names one. Brief it with the plan's
lines for its piece copied whole, a worktree and branch off the base, and the database and port it
may use. A plan's lines are settled: if one is wrong, ask before anyone builds something else.

**Check.** Use the result yourself, the way each person who'll touch it would, on a phone and a
desktop. Meanwhile, get one fresh review. It takes a few minutes, so run it in the background:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/assets/review.py" --repo <worktree> --base <commit> --ask <ask.md> \
  --with <unchanged files it depends on> --hide <names.txt>
```

`ask.md` says what the work is for and what must be true. Leave out how it was built, and set no
limits of your own. `names.txt` lists people's names to mask. Add `--reviewer codex` only when the
user asks for it.

**Fix.** Make each blocker and major happen, the way it runs live, before the builder gets it. Drop
the ones you can't, and say so in the report. After two rounds of fixes, stop and report what's still
open.

**Finish.** Run a slow test suite once, on the finished code: not on the base, and not in the builder.
Mark the slice done in the plan, commit, and report. A push, a PR, a merge and anything live each wait
for the user's word.

A typo or a wording change can skip the review. A slice of a plan never does.
