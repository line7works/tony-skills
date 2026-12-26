# OB Dragon Fix Log

What went wrong when OpenBot ran the dragons, and what to fix in the next OB version. Nothing here is fixed yet. Every proposed
fix waits for Tony's yes, and goes into a new copy (OB-2). The saved OB-1 files in `plugin/` stay as they are.

## Where this comes from

A separate agent logged OpenBot's dragon runs from their own records. This page is a summary of that log.

- **Covers:** 2026-12-17 to 2026-12-21 (Pacific), 38 runs. 36 of them reached a review.
- **Kind of run:** 14 were real jobs. The other 24 were tests or upkeep on the agents themselves, but they ran the same dragons.
- **Versions:** 35 runs were on 1.3.1 and 3 on 1.3.2. The two differ only in the builder (Opus 5.5, then Opus 5.6), so faults in
  the skill's steps carry over.
- **Checked again on 2026-12-25:** the counts for fixes 1 and 2 were recounted from the original session records.
- **Missing:** at least one build, on 2026-12-18, never reached the log.
- **Not in here:** the raw records. They hold private work and stay out of this repo. Run codes like `daab9c63` point into them.

## The fix list

| # | Fault | Seen | Whose fault | What 2.0.0 does about it |
|---|---|---|---|---|
| 1 | Opening line late or missing | 16 of 29 times the skill loaded | Skill wording, probably | Dropped the line |
| 2 | Builder launched in the foreground | 6 of 33 builder launches, in 5 runs | Skill wording, probably | Doesn't say how to launch the builder |
| 3 | Reviewer missed a major fault | 3 runs | Reviewer, and what it's asked | Added a tester and a stricter reviewer prompt |
| 4 | "Clean" recheck, but still broken in real use | 1 run | Skill: asks for a live retry only on web pages | The session retries every fixed fault itself |
| 5 | A fix that didn't fix it | 1 run | Builder | The builder must make the fault happen first |
| 6 | Final report missing its required lines | 2 runs | Skill wording, probably | Dropped the report template |
| 7 | Review copies staged by hand every time | 10 of the 14 real runs | Skill: no script | Has a script, `assets/review.py` |

"Skill wording, probably" means the instruction is there and clear, but was missed often enough that the wording is the likely
cause. The log itself filed those under the session running the job.

### 1. Opening line late or missing

- **The rule:** "Your first message after the skill loads, before any tool call, is the dragons line."
- **What happened:** the line came after 1 to 79 tool calls. In several runs it appeared only in the final report. All 3 loads of
  1.3.2 missed it.
- **Why it matters:** you can't see which version and which models are running until the work is done.
- **Proposed for OB-2:** let the plugin's hook print the line when the skill loads, so nobody has to remember it. If that can't
  work, drop the rule.
- **Test:** start 3 runs. The line shows before the first tool call in all 3.
- **Status:** open

### 2. Builder launched in the foreground

- **The rule:** "Brief each builder with the template below and launch it in the background."
- **What happened:** the session sat and waited for the builder. In one run (`c01cdb1f`) the second builder started 12 minutes
  after the first.
- **Proposed for OB-2:** put `run_in_background: true` in the builder's row of the dragons table, beside the model and effort.
- **Test:** run one job with two builders. Both launch in the background, before either one reports.
- **Status:** open

### 3. Reviewer missed a major fault

The session's own check caught all three, and each was fixed.

| Run | What the reviewer missed | What would have caught it |
|---|---|---|
| `884745e6` | A button label broke onto two lines at phone and desktop width | Looking at the page. The reviewer only reads code |
| `7eedcaac` | A status stayed stuck after a dropped item came back | Running it with made-up data |
| `daab9c63` | One line of the spec was never done. The reviewer read the file and answered CLEAN | Checking the spec line by line |

- **Proposed for OB-2:** the review ask lists what must be true, and the reviewer answers each line: met, not met, or can't tell.
  For anything with a screen, the reviewer also gets the session's screenshots, after it has read the code.
- **Not an option:** a second reviewer. Tony ruled on 2026-12-14 that the dragons use one.
- **Test:** give the reviewer these three changes as they were before the fix. It should catch at least the first and third.
- **Status:** open

### 4. "Clean" recheck, but still broken in real use

- **What happened:** in `4ab8b0c7` the recheck came back CLEAN, then a live try showed it still failed. That took a second fix
  lap, and the run ended partly done.
- **The wider sign:** all 18 rechecks in the log came back CLEAN. A recheck reads the fix; it doesn't run it.
- **Proposed for OB-2:** after the recheck, the session makes each fixed fault happen again on the finished code before merging.
- **Test:** the report says how each fixed fault was tried again.
- **Status:** open

### 5. A fix that didn't fix it

- **What happened:** in `a5f55dc7` the builder's fix saved a record before the message it stood for had gone out. The session
  caught it by reading the fix, before the recheck.
- **Proposed for OB-2:** the fix message tells the builder to make the fault happen first, then fix it, then add a test that would
  have caught it.
- **Test:** each fix comes back with a test that fails without it.
- **Status:** open

### 6. Final report missing its required lines

- **The rule:** keep Privacy and Waiting on you even when they're empty, and drop only the other empty lines.
- **What happened:** two reports came back with most of the template missing. Both runs had taken a new message partway through.
- **Proposed for OB-2:** say that the last report of a run covers the whole run, whatever arrived in the middle.
- **Test:** send a change partway through a run. The final report still has every line that applies.
- **Status:** open

### 7. Review copies staged by hand every time

- **What happened:** copying the files, masking private details and scanning them took 3 to 4 hand-typed commands per run.
- **Proposed for OB-2:** a script. Try 2.0.0's `assets/review.py` first instead of writing a new one.
- **Test:** one command makes the copy, and its scan shows 0 private details.
- **Status:** open

## Also known, from other records

These came from the first OpenBot runs, not from the log above.

- **No git repo:** the skill doesn't say what to do when the work isn't in one. Those runs used a throwaway repo and copied the
  result back.
- **Old model name:** the Codex reviewer option names `gpt-6-astra`. 2.0.0 uses `gpt-6.3-astra`.

## Leave these out of the comparison

These faults came from OpenBot, or from the OpenBot agent's own rules. Changing the dragons won't fix them, and they don't count
for or against either version.

| Fault | Runs |
|---|---|
| OpenBot cut the final report short on its way to the main chat | 21 |
| Main chat got extra status lines or whole reports on other agents' jobs | 18 |
| Report was rewritten instead of passed on word for word | 14 |
| OpenBot delivered a report without waking the main chat | 4 |
| Finished thread left open | 2 |
| A reply went to the wrong agent | 1 |

## What worked, so keep it

- The builder used the right model and effort on all 33 launches.
- The reviewer was called the right way in all 36 runs that used it, from a folder with no private name in its path.
- Follow-up work went back to the same builder, which still knew the job.
- The session's own check, before the reviewer's, caught all three faults the reviewer missed.
- One run hit the limit on fix laps and stopped to ask instead of looping.

## Numbers to compare with 2.0.0

| From the 38 logged runs | OB-1 |
|---|---|
| Reviews | 51 |
| Blockers reported by the reviewer | 0 |
| Majors reported by the reviewer | 38 |
| Major faults the reviewer missed, that we know of | 3 |
| Runs that needed a recheck | 14 of 36 |
| Rechecks that came back clean | 18 of 18 |
| Typical review time (median) | 121 seconds |
| Typical recheck time (median) | 57 seconds |

The reviewer's majors are its own ratings, before anyone checked them. A missed fault only shows up when something else catches it,
so the real number could be higher. In 3 runs the records were cut and can't show either way.

**How to compare fairly:** give OB-2 and 2.0.0 the same jobs from the same starting commit, and score the same things: major faults
that reached the end, faults only the session caught, fix laps, and time. 2.0.0's own findings are in
`docs/build-skills-findings.md`, but those came from different and mostly bigger jobs, so don't compare the two lists directly.

**Before comparing:** make sure the logging agent can read 2.0.0 runs. The two versions call the reviewer differently, so an agent
that only knows 1.3.x reports that no reviewer was used.
