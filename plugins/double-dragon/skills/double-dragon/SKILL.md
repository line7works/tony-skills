---
name: double-dragon
description: >-
  Gets work built and proven: one dragon builds it, then two fresh ones try to break it, a tester who
  uses it and a reviewer from another lab who reads the code, while this session runs the job. Use
  when the user types /double-dragon, says to use Double Dragon or the dragons, or asks to build a
  slice of a plan ("build slice A", "build the next slice"). Also for a one-off fix, small feature,
  clean-up or docs change they want built and reviewed in one go. Not for writing a plan (/blueprint)
  or for the final review of a whole finished build (/vertical).
argument-hint: "<slice or task> [builder <model> <effort>] [reviewer codex]"
---

# Double Dragon

One dragon builds. Then two fresh ones try to break it: a tester who uses it, and a reviewer from
another lab who reads the code. You run the job. You don't write the code, because you're the one who
judges it.

**Build.** Launch `double-dragon:builder`, one for each piece that shares no files with the rest. Its
file sets the model and effort, so pass neither unless the user names one. Brief it with the plan's
lines for its piece copied whole, a worktree and branch off the base, and the database and port it
may use. A plan's lines are settled: if one is wrong, ask before anyone builds something else.

**Check.** Once the pieces are together, send both at the same time, in the background. Tell them what
the work is for and what must be true. Leave out how it was built, and set no limits of your own.

- **Tester:** launch `double-dragon:tester`, whose file also sets the model and effort. Add how to run
  the work and sign in. The database and port are its alone until it reports.
- **Reviewer:** put what you'd tell it in `ask.md`, and people's names to mask in `names.txt`. Add
  `--reviewer codex` only when the user asks for it.

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/assets/review.py" --repo <worktree> --base <commit> --ask <ask.md> \
  --with <unchanged files it depends on> --hide <names.txt>
```

Meanwhile, read the change yourself against the plan's lines.

**Fix.** Make each blocker and major happen yourself, the way it runs live, before the builder gets it.
Drop the ones you can't, and say so in the report. After two rounds of fixes, stop and report what's
still open.

**Finish.** Try every fixed fault again yourself on the finished code. Run a slow test suite once, here:
not on the base, and not in the builder. Mark the slice done in the plan, commit, and report. A push, a
PR, a merge and anything live each wait for the user's word.

A typo or a wording change can skip both checks. A slice of a plan never does.
