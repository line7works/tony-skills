---
name: blueprint
description: >-
  Writes one build plan, cut into slices, from an idea, a discussion or a spec. Use when the
  user types /blueprint, or says plan this, scope this, spec this out or slice this up, or has
  talked an idea through and wants it ready to build. Covers new apps as well as features. Not
  for building a slice (/double-dragon), reviewing a finished build (/vertical), or a change
  that fits in one sentence.
argument-hint: "[topic, or a doc to plan from]"
---

# Blueprint

Turn what has been talked through into one plan that a fresh session, with none of this
conversation, can build from. You draw the plan. You build nothing.

The builder takes every line of the plan as settled. So keep what the user decided apart
from what you chose, and never write in a requirement nobody gave you: it would get built
as if they had asked for it.

## 1. Read first

Read the conversation, any doc the user names, and the repo: its instructions file, its
docs, and the code this change touches. Note what the user decided, what they ruled out,
and the words they used. If a plan for this already exists, continue it in place.

If the whole change fits in one sentence, say it needs no plan and stop.

## 2. Ask what only they can answer

Ask in chat, in one numbered batch, so they can reply "1a, 2b". Give each question lettered
options, what each option costs, and your recommendation. Describe the options by what a
person using the finished thing would see; the user may not know the code.

A question earns its place when the answer could differ from your recommendation and would
change what gets built. Look up anything the repo or the conversation answers. Make small,
reversible choices yourself and list them as your calls.

Plans tend to miss these, so check each one before you send the batch:

- what shows when content is missing, or before anyone has used it
- who can change it, and who can see what, and when
- how it goes live: slice by slice or all at once, who turns it on and from where, and what
  people see until then
- the edges: none, one, too many, too late
- which existing page, wording or rule this makes wrong

For something new, with no code yet, start with the choices that are expensive to undo. Ask
who uses it first, by name, and what they must be able to do. Then lay out two or three
structures that differ in where it runs, where its data lives or what it is built with, and
say what each makes hard later. The user picks. If nothing needs a server or has to be
remembered, say so; a single page is a fine answer.

End your turn and wait. Ask a second batch only about what the answers opened up. If an
answer settles a different question than the one you asked, record it, then ask the narrow
one again.

## 3. Write the plan

Save it as `docs/plans/<YYYY-MM-DD>-<topic>.md` in the repo it belongs to, or as
`~/Documents/<topic>-plan.md` when there is no repo yet. Keep it short enough that the user
will read all of it. Drop any section that would be empty, except Open and Punch list.

```
# <Topic>: build plan (<date>)

<Two or three sentences: what this is, who it is for, what it lets them do.>

## Decided
- <decision> ("<their words, short>")

## My calls
- <choice you made>: <why>

## Not building
- <thing>: <why>

## Open
- <question> · blocks <slice>

## Ground rules
- Waits for the user's word: <pushes, merges, live data, anything else the repo gates>
- <test commands, and facts a builder would miss>

## Slice A: <name>
Status: not started
Goal: <one sentence>
Done when:
- <what must be true> · check: <test, command, or what to look at>
Touches: <files or areas>
Needs: <nothing, or a slice>

## Punch list
```

Cutting slices:

- One slice is what one session can build and check in a sitting. Two or three is normal
  for a feature.
- Each slice ends with something working that a person can see or run. Nothing waits on a
  later slice to be hooked up.
- The slice that proves the idea comes first.
- Say what must be true and leave how to the builder, unless the user or the repo rules on
  how. Point at existing code worth reusing.
- "Works correctly" can't be checked. "A bar with no map shows the coming-soon frame" can.

## 4. Check it

Reread the conversation against the plan and fix what you find:

- Every decision the user made is there, and means what they meant.
- Every other requirement traces to an answer, a doc or the repo. Anything else moves to
  My calls or Open.
- Every file the plan calls existing is there.

If the plan has more than one slice, get a cold read from a model made by a different lab.
Running this skill covers that one send, of the plan and nothing else. Copy the plan into an
empty scratch folder as `plan.md`, swap names, contact details and anything private for
stand-ins, and call `mcp__antigravity__ask_gemini` with `mode: plan` and that folder as `cwd`:

> Read plan.md with file-reading tools only; shell commands are denied. You start building
> this tomorrow and have seen nothing else. What would you have to ask first? What
> contradicts itself? What would you build wrong?

If the reply moves to the background, wait for it. Weigh each point against the conversation
and the repo: fix what you can, drop what doesn't hold, and keep what only the user can
settle. With no tool or an empty reply, say the cold read didn't happen.

## 5. Hand it over

Post in chat: the path, one line per slice, your calls for them to overrule, what the cold
read changed, and a second lettered batch for anything still open. When they answer, update
the plan.

Stop there. Building starts when the user says so.
