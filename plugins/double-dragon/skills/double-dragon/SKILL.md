---
name: double-dragon
description: >-
  Gets work built and proven with two dragons: a builder, and a reviewer from a different lab that
  tries to break it, while this session briefs them, uses the running result and gets every real
  fault fixed. Use when the user types /double-dragon, says to use Double Dragon or the dragons, or
  asks to build a slice of a plan ("build slice A", "build the next slice"). Also for a one-off fix,
  small feature, clean-up or docs change they want built and reviewed in one go. Not for writing a
  plan (/blueprint) or for the final review of a whole finished build (/vertical).
argument-hint: "<slice or task> [builder <model> <effort>] [reviewer codex]"
---

# Double Dragon

One dragon builds. A second, from a different lab, tries to break what it built. You brief them,
use the result yourself, get every real fault fixed, and report. You don't write the code, because
you're the one who has to judge it.

## 1. Read the job

If there's a plan, read all of it, in whatever shape it's in, and the repo's instructions. With no
plan, what the user asked for is the spec. Treat its lines as settled. If one is wrong or can't be
built as written, ask before anyone builds something different.

Ask only what the user alone can answer, in chat, in one numbered batch. If nothing needs asking,
go. When a question comes up later, ask it and keep everything else moving.

Then set up:

- Check that whatever this piece needs is already built.
- Start a feature branch from the base the repo names, never on main. If the checkout holds
  uncommitted work, ask how to build on it.
- Run the quick checks on that base (types, lint, unit tests), so you can tell old failures from new
  ones. Leave a slow suite alone for now.
- Split the work only where the pieces share no files. Each piece gets its own builder, all at once.

## 2. Send the builder

Launch the agent `double-dragon:builder` in the background, one per piece. Its file sets the model
and effort (Opus 5.6, medium), so pass neither, unless the user named others for this run. The brief
holds:

- the goal, and why it matters
- the plan's lines for this piece, copied whole: what must be true, and what isn't in it
- the worktree path, branch and base commit
- which files are its own, and which belong to another builder
- the commands to check with, and which local database, port or device it may use
- facts it needs, with the ones you haven't checked marked as unchecked

## 3. Check it yourself

Read the whole diff and run the quick checks. Once they pass, send the review (step 4) and keep
checking while it reads.

Walk the plan's list of what must be true and do each check. Reading the code isn't a check.

If a person will see the change, use it the way they would, at phone and desktop size: as each kind
of user who can reach it, before anything has been filled in, pressing the same button twice fast,
leaving and coming back. Past runs found their worst faults this way, after the review had passed.
For images, video or sound, look at samples or listen to them.

Settle anything the builder says it skipped or wasn't sure of.

## 4. Send the review

Write `ask.md`: the goal, what must be true, and what the user or the plan left out of this piece.
Add no limits of your own, because the reviewer stays quiet about whatever you rule out. Leave out how
it was built and why, so it forms its own view. Then run this in the background:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/assets/review.py" --repo <worktree> --base <commit> --ask <ask.md> \
  --with <unchanged files the change depends on> --hide <names.txt>
```

It copies the change and the files you name into an empty folder, masks private details, sends that
folder to Gemini and prints the review. Put client, guest and staff names in `names.txt`, one per
line. If the repo has a rule about what may leave the machine, add `--prepare`, check the copy
against the rule, then send it with `--send`. `--reviewer codex` switches labs when the user asks for
it or a Gemini model did the building.

Make each blocker and major happen before you believe it. Reviewers are sometimes wrong, often
because a file they needed wasn't in the copy. Drop what doesn't hold, and keep the reason.

## 5. Get it fixed

Send every blocker and major that holds, yours and the reviewer's, to the same builder in one
message: what someone does, what goes wrong, what should happen instead. Leave the minors for the
report unless the user wants them fixed.

When the fixes are in, run the quick checks and repeat every failing case yourself. If a fix added
logic that wasn't there before, send the review again with `--base` at the commit before the fix.
Fixes nearly always do what they claim, but about one in six brought a new fault along.

Two rounds of fixes is the limit. If a blocker or major is still open after that, stop and tell the
user what you know. Work that won't settle under patching usually needs a different design, and
that's their call.

## 6. Finish

- With several builders, merge their branches onto the feature branch and remove the spare worktrees.
- Run every suite on the finished code, the slow ones included. Once is enough: a slow suite run at
  every step ties up the database and holds everyone up. If a test fails, run that one on the base
  before you blame the change.
- Mark the slice done in the plan, in the plan's own terms, with the date. Add open minors to its
  punch list. Commit.
- Report in chat, short: what works now and how to see it, what the checks and the review caught,
  calls you made for the user (looks included), what nobody checked, and what waits on them.

Then stop. A push, a PR, a merge to main, and anything live or paid (a hosted database, a deploy, a
real send) each wait for the user's word, a retry included.

## When to do less

A typo, a wording change or a removal can skip the reviewer: check it yourself and say you skipped
it. A slice from a plan never skips it, and neither does anything that touches sign-in, permissions,
money, personal data or a migration.

Asked to review or clean up code that's already there? Review first, with `--files <paths>` in place
of `--base`, then brief the builder with what holds.
