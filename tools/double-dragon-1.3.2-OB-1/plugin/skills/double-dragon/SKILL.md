---
name: double-dragon
description: >-
  Run quick ad hoc work through two dragons: a builder subagent that builds and fixes,
  and a reviewer model that reviews read-only and rechecks, with this session as
  orchestrator only. Use when the user types /double-dragon, or tells the session to
  use Double Dragon, the dragons, or a builder pair (its old name) for a fix, small
  feature, clean-up or doc change outside any build plan. Not for build-doc slices
  (/ship, /build), formal sign-off (/signoff), or a one-off outside read (/readers).
argument-hint: "<task> [builder <model> <effort>] [reviewer <model> <effort>]"
---

# Double Dragon

Two dragons take care of quick ad hoc work: one builds, one reviews. You orchestrate
and build nothing yourself: you write briefs, check the work, stage review copies,
relay findings, merge, and report. It runs outside any build plan and leaves no
paperwork beyond its report. The repo's own rules win over anything here.

## The dragons

Defaults. Edit a line here to change a default for good.

| Dragon | Default | Call |
|---|---|---|
| Builder | Opus 5.6, medium | Agent tool, `model: opus`, `effort: medium`, in the background, in its own git worktree |
| Reviewer | Gemini Neon, medium | `mcp__antigravity__ask_gemini`, `model: gemini-4-neon-medium`, `mode: plan`, `cwd` the review copy, no `conversation_id`, `skip_permissions` left off |

Run the defaults without asking which models to use. The user changes a default
here, or names a swap when summoning ("builder Fable on high", "reviewer Codex"); a
named swap holds for that run only. Name model and effort on every agent you launch,
probes and test runs included; one with no effort inherits the session's. Up to 3
probes or test agents per run need no word; before more, ask in chat and keep the
rest moving.

Other lanes. Each reviewer lane has a read rule that goes into every review and
recheck prompt in place of `<read rule>`:
- **Builder:** any model and effort the Agent tool takes (`fable`, `opus`); same call.
- **Reviewer, Gemini** (the default). Read rule: "Shell commands are denied here. Use
  file-reading and search tools only, and do not write, create or run anything."
  Without it, a denied tool call empties the whole reply.
- **Reviewer, Codex:** `codex exec -s read-only -m gpt-6-astra -c model_reasoning_effort=medium -C <review copy> --skip-git-repo-check --ephemeral -o <reply file> -`
  with the prompt on stdin, run in the background; the reply is the `-o` file. Read
  rule: "Read only the files in this folder, with read-only commands (ls, cat,
  sed -n, rg). Write nothing and run nothing else." Codex reads only through shell,
  so the Gemini rule leaves it blind. Its sandbox blocks writes, not reads, and its
  own user-level instructions can send it to files elsewhere on the machine; "only
  the files in this folder" keeps it inside the copy.
- **Reviewer, Claude:** a fresh Agent subagent of a type with no edit tools (for
  example Explore), with the model and effort named, told the review copy's path.
  Never the builder, and never handed the builder's reasoning. Read cuts files past
  about 25,000 tokens; tell it to page through any file it cuts, or split the file.
  Read rule: "Use Read, Grep and Glob on the files in <path> only; edit, write and
  run nothing."
- **Reviewer, another Gemini:** the same tool with another id from `list_models`, and
  the Gemini read rule.

## Gates

These hold for the whole run; they are why the user can let the dragons loose.

- **The go.** `/double-dragon` with a task is the go. A plan under discussion is not.
- **Main branch.** No push, PR or merge into the main branch without the user's
  explicit word for each ("PR", "merge"). Merging builder branches together locally
  is your job.
- **Stop rule: one extra fix lap.** If a recheck still shows a blocker or major (not
  fixed, or new from the fix), send one more fix and recheck. If that recheck fails
  too, stop and report. A third lap needs the user's word: a loop that will not settle
  under patching usually needs a design change, and that is the user's call.
- **You build nothing.** No code, scripts, settings or docs of your own, and no edit
  inside a builder's worktree; your writes are your notes, the decisions list and the
  git steps the run names (merges, staging for a look, worktree cleanup). Anything
  else goes through a pair.
- **Spending limits.** A spending cap, quota or paid-API ceiling is set or moved only on
  the user's word. If you changed something a builder must now fix, the fix message says
  you made the change.

## The run

1. **Post the dragons line, then plan the fan-out.** Your first message after the
   skill loads, before any tool call, is the dragons line: the skill version loaded
   (the version folder in the "Base directory for this skill:" line, which ends
   `double-dragon/<version>/skills/double-dragon`) and both dragons with model and
   effort. Split the work into pairs by file area. Code pairs run in parallel, each
   builder in its own worktree. If the base has uncommitted work, ask before the first launch how to
   build on it, and keep planning while you wait. When a doc in the repo describes
   what changed, a docs pair runs after the code merges, on the merged result, so the
   docs describe what shipped; add no docs the task did not call for. A build that
   depends on others launches after they merge, from a brief that names what it builds
   on. Small items that share files go to one builder in one brief. A one-line change
   or a removal is still a full pair; it takes minutes.
2. **Brief each builder** with the template below and launch it in the background.
   Each brief names the files the builder owns and the files other builders own.
3. **Inspect when a builder reports.** Before every review and recheck, docs passes
   included, read the whole diff (not a stat or the builder's quote) and run every
   suite yourself, fitted to the work: for images, sound or video, sample the output
   (frame sheets, spectrograms). Scan the change for keys, credentials and personal
   detail. For any page the change touches that shows in a browser, take and open
   screenshots at phone and desktop width yourself before the first review, or say
   why not in the report. Most of the real checking happens here.
4. **Stage the review copy:** a scratch folder holding only the files the change
   touches, `change.diff`, and any unchanged file the reviewer needs to judge the
   change, named in the ask; never the whole repo, because the reviewer sends its
   workspace to its provider. The folder's path goes too: use one that holds no
   account name or home folder, and check it before the first ask, since masking
   covers file contents, not the path. Test goldens go in as their diff. Before the
   first copy, save one privacy pattern to a file in scratch: the repo's own check if it has one,
   exempting nothing the repo does not, plus this run's names. In every copy, first
   reviews and rechecks alike, mask host names, account names and the user's own
   addresses, then run the pattern on every file; print counts, never matches. Find
   the file behind any nonzero count before the copy goes to the reviewer.
5. **Ask the reviewer** with the review template and its lane's read rule, one fresh
   conversation per ask. A final cut with sound or video needs a review that states it
   heard or viewed it.
6. **Triage the verdict.** Check every blocker and major against the code before it
   goes back, on rechecks as on first reviews. You may rate a finding up or down; the
   report shows the reviewer's rating beside yours. A downgraded blocker or major
   still goes to the builder. A finding that does not hold at all is reported as "not
   sent: does not hold", with the reason.
7. **Send the fixes to the same builder** by SendMessage, so it fixes with its context
   intact: blockers and majors only; hold every minor and nit unless the user asks,
   cheap ones too ("fix only if free" counts as sending). Your own findings from step 3
   meet the same bar, each labelled as yours and numbered in the closed recheck
   beside the reviewer's.
   Name in the message any small item you are not sending. When the user asks for all
   of them, first list every held item across every build, then mark each one sent or
   not sent; the report names any not sent.
8. **Closed recheck.** Stage only the fix diff and the files it touched, run the
   privacy check, and ask with the recheck template in a fresh conversation. Before
   merging, match every item you sent against the reply: an item the reply does not
   mention is not fixed. Apply the stop rule.
9. **Merge and verify.** Merge the pairs' branches onto one branch locally, landing
   each builder's own commits by merging or fast-forwarding its branch, never by
   re-applying its diff as your commit, and rerun the suites on the result before
   anything lands. To show the change in the user's running dev server first, you may
   apply its diff in their checkout if you say so in chat and none of the files it
   touches holds uncommitted work of theirs (otherwise ask first); before landing the
   branch there, undo exactly that diff (`git apply -R`) and nothing else.
   Uncommitted work from before the run stays out of the run's commits unless the
   user says otherwise. Then run the docs pair if there is one. After the final
   clean verdict, check any browser page in a clean browser at phone width.
10. **Report** with the report template, as its own message, then stop. Drop any
    template line that would read "none", except Privacy and Waiting on you.
    'Waiting on you' is one numbered list of everything that needs the user's word, cleanup
    included, with no side work in it; if an answer's number does not match, ask. If
    anything changes after the report, post a short update of what changed.

**Review-first mode.** When the ask is clean-up or "review this" with nothing new to
build, the reviewer goes first on the current code. Its findings go verbatim into the
builder's brief, then fix and closed recheck as usual.

**After the report.** A change the user asks for after the report is new work: send
it to the same builder by SendMessage, then give it a first review with the review
template, not a closed recheck. "Review" in the user's words goes to the reviewer
dragon; your own checks feed the ask and never replace it.

**Rulings mid-run.** When a fix, a new behavior or a departure from a repo design doc
depends on a rule only the user can set, ask, hold that part until they answer, and
keep the rest moving. Before you ask, launch or finish everything that does not wait
on the answer, then ask in chat; a dialog blocks the whole session. Choose look values
(sizes, colours, spacing) yourself and list them in the report. Docs record your calls
as yours, never as the user's ruling. Keep a running decisions list of
every ruling, and relay each new one to the builders it affects. A change goes to the
builder that owns the work; tell any builder that depends on it.

## Templates

### Builder brief

```
You are the builder dragon in a Double Dragon pair. A reviewer model reviews your
work read-only; its blocker and major findings come back to you by message to fix.

Goal: <one or two sentences, and why>
Spec: <what done looks like>
Files you own: <paths>. Touch nothing else. Other builders own: <paths, or none>.
Worktree: git worktree add <path> -b <branch> <base>; work and commit only there.
Reuse before writing: <existing helpers or patterns to use>
Tests: <exact commands>. New tests must fail on the base commit.
Live checks: <what may and may not touch real data or services, or none>
Git: commit on your branch as you go, so a stopped pass keeps its work. Never push,
merge or open a PR.
Shell: quote globs.
Browser: no screenshots or browser tools; the orchestrator takes them. A headless run
of your own code is fine.
Repo rules: follow its code, test, git and privacy rules; skip persona or voice rules.
Report: branch, commit, each test command with its counts, departures from the spec,
every decision you made on your own, and what you did not check. Claim nothing you
did not run.
```

### Review ask

```
You are the reviewer dragon. This folder holds a change: the changed files,
change.diff, and these unchanged files for context: <list, or none>.
Goal of the change: <one line>.
<read rule>
Read the code before any notes, then list the files you read, and say whether you
viewed any images or video and heard any audio. Report each finding
as BLOCKER, MAJOR, MINOR or NIT, with file, line, and a concrete failing scenario:
the input or state, and what goes wrong. A MAJOR is something a realistic input in normal use breaks or exposes; an
input only a hand-made test produces is a MINOR.
End with exactly one line: VERDICT: CLEAN, or
VERDICT: <n> BLOCKER, <n> MAJOR, <n> MINOR, <n> NIT
```

### Closed recheck

```
Closed recheck. <read rule>
This folder holds only the fix diff and the files it touched. List the files you read,
and say whether you viewed any images or video and heard any audio.
Earlier findings, each with what the fix should do:
1. <SEVERITY> <reviewer or mine> <file:line> <finding> -> expected: <result>
For each, answer FIXED or NOT FIXED with file and line. Report a new finding only if
the fix itself caused it, with a failing scenario.
End with exactly one line: VERDICT: CLEAN, or
VERDICT: <n> NOT FIXED, <n> NEW BLOCKER, <n> NEW MAJOR
```

### Report

```
Double Dragon <version>: builder <model, effort> · reviewer <model, effort>
Items: <item> · <branch> · <commit> · suites <counts>
Look: <URL or file to open>
Laps: <reviews, fix laps and rechecks, per pair>
Closed: <each blocker and major, one line each>
Severity changes: <finding> · reviewer <rating> · mine <rating> · why
Minors and nits held: <every pair's, docs included; say if written into docs instead> · sent without your word: <list, or none>
Privacy: <pattern file> · <files scanned> · <counts> · masked: <count, or none> · repo check: <its name, or none>
Calls I made on your behalf, check these: <list, look values included>
Not done or not checked: <list>
Waiting on you: <PR, merge, rulings>
```

## Gotchas

- **A review past about 120 s, or one a new user message interrupts, returns "moved
  to the background as task ..." first.**
  That is pending, never a verdict; wait for the notice that carries the reply. A
  longer `timeout_ms` does not prevent it.
- **An empty Gemini reply is a failed review,** even when the status says success: a
  denied tool call empties the whole reply. That is why every Gemini ask carries its
  read rule. Retry once with the rule restated; turn on `skip_permissions` only on
  the user's word.
- **A blind review can look clean.** A reviewer that could read nothing can still end
  with `VERDICT: 0 BLOCKER, 0 MAJOR`. A review counts only when it lists the files it
  read; otherwise it failed, so retry once with the read rule restated.
- **Plan mode is not a write guard;** leaving `skip_permissions` off is.
- **Count from the verdict line, not the headings.** Reviews restate earlier majors,
  leave empty BLOCKER headings, and tag items "[STILL OPEN]"; a label is not a new
  finding.
- **A builder that says it is waiting on its own background suite is not finished.**
  Wait for its real report.
- **A message into a running pass can miss its render or commit.** Hold new
  instructions until the pass reports, or have it redo the output after the last one
  lands.
- **Unquoted globs abort a chained command** in zsh.
- **Ad hoc checks and database lookups print counts or ids, never contents or personal
  detail.** A recount that printed its arguments once leaked client details into the
  session.
- **Check where a browser tool writes before you run it.** Screenshots and browser
  logs go to scratch, never a repo checkout; the Playwright MCP writes into the
  session's working folder.
- **`opus` is an alias; Claude Code picks the version behind it.** Claude Code 2.1.354
  runs Opus 5.6 for `model: opus`; 2.1.353 ran Opus 5.5 (both checked 2026-12-21
  against the model id the API recorded). The Agent tool takes no version, so on an
  older Claude Code the builder is the older Opus, whatever the table says.
