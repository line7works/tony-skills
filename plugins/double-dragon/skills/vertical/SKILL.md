---
name: vertical
description: >-
  The final review of a whole finished build, once every slice is done: fresh eyes use it, read it and
  look for what breaks where the slices meet, then the user gets one short list in chat. Use when the
  user types /vertical, or asks for a vertical review, a whole-build review or a final review before a
  build ships. It fixes nothing. Not for one slice or a small change (/double-dragon).
argument-hint: "<plan or branch> [reviewer codex]"
---

# Vertical

Each slice was checked on its own. This is the walk through the whole house, looking for what breaks
where the slices meet. You run it and judge what comes back. You fix nothing.

**Ready?** Every slice in the plan should be done. If one isn't, say which, and ask whether to go
ahead without it. The base is the commit the build started from.

**Look.** Send all of these at the same time, in the background. Tell each one what the whole build is
for, who uses it and what must be true of it as a whole. Leave out how it was built and what earlier
reviews found, and set no limits of your own.

- **Tester:** launch `double-dragon:tester` to use the app from start to finish as each kind of user,
  across the slices. Skip the slice-by-slice lines, which were already checked. Add how to run it and
  sign in. The app, its database and its port are the tester's alone until it reports.
- **Inspectors:** launch `double-dragon:inspector`, one for each area where a fault would hurt most,
  such as sign-in and permissions, saving and publishing, money or personal data. Four at most.
- **Reviewer from another lab:** put what you'd tell the others in `ask.md`, and people's names to mask
  in `names.txt`. Add `--reviewer codex` only when the user asks for it.

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/assets/review.py" --repo <checkout> --base <commit> --ask <ask.md> \
  --hide <names.txt>
```

Each agent's file sets its model and effort, so pass neither.

**Prove it.** Put the lists together. Make each blocker and major happen yourself, the way it runs live,
before it counts. Drop the ones you can't, and say how many.

**Report** in chat, short, worst first: what someone does, what goes wrong, and where. Then what held
and what nobody could check. Write no report file, change no code, and leave the plan alone. The user
picks what gets fixed, and `/double-dragon` fixes it.
