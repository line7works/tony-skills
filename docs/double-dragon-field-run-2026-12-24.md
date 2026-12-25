# Double Dragon field run, 2026-12-24 to 12-25

A log and the learnings from one long `/double-dragon` run, kept so the skill can absorb what held up and what didn't. The run used double-dragon **1.3.1**; the plugin is at **2.0.0** now (pinned agents, a tester, `assets/review.py`), so each learning says whether 2.0.0 may already cover it.

**Scope note.** Only `/double-dragon` ran. `/blueprint` and `/vertical` were not invoked on this build: there was no plan doc and no final whole-build review. Learnings about them below are what this run suggests, not observed runs.

## The job

A single-file interactive web page for the Line 7 Arcade: an anime-western QTE and choose-your-own-adventure retelling of a real family event, with illustrated frames rendered from likeness photos of real people (one a minor), an ElevenLabs audio sprite made on another Mac, a scoring card, and an arcade leaderboard API. Mid-run the owner added a fix to the arcade's upload path (two repos, one public), then a series of design turns: an intro, more motion, in-between frames, and a reversal from landscape-first to portrait-first.

## Log

| Pair | Builder runs | Reviews | Blockers / majors found | Fix laps |
|---|---|---|---|---|
| Audio cue sheet | 1 | Gemini | 1 major | 1, recheck clean |
| Soundtrack | 1 | Gemini, heard audio | 3 majors + 1 own | 1, recheck clean |
| Scoring and results | 1 | Gemini | 4 majors | 1, recheck clean |
| Art (stills) | 1 + re-renders | Claude subagent (images) | 1 blocker, 3 majors | 1, recheck clean |
| Leaderboard API (site repo) | 1 | Gemini | 1 own major | 1, recheck clean, PR merged |
| Player integration | many passes | Gemini | 1 blocker, 4 majors; later 2 checker majors | 2, rechecks clean |
| Size fit (page under the old upload cap) | 1 | Gemini, heard audio | 0 | 0 |
| Arcade upload fix, site | 1 | Gemini | 0 | 0, PR merged |
| Arcade upload fix, CLI (public repo) | 1 | Gemini | 0 | 0, PR merged |
| Attract board + landscape advice | 1 | Gemini | 3 majors (1 own, live) | folded into the next job |
| Portrait first | 1 | Gemini | 4 majors (wrong test viewports) | 1, recheck: 3 fixed, 1 "not fixed" that the checker disproved |
| Intro + text motion | 1 | Gemini | 1 major | 1, recheck clean |
| In-between frames | 1 | Claude subagent (images) | 0 (1 minor rated up to major) | 1, recheck clean |
| Motion pass | 1 + wiring | Gemini | 5 majors | 1, recheck clean |
| Integration of two parallel branches | 1 | Gemini | 0 (but the merged page did not boot) | 0 |

Roughly 30 review and recheck asks, no stop-rule trip (never a third lap), and three PRs merged on the owner's word.

## What held up

1. **Builder in a worktree, reviewer from another lab, orchestrator builds nothing.** Every real bug that reached a review came back with a concrete scenario. The orchestrator never had to touch code, which kept triage honest.
2. **Closed rechecks.** Short and decisive. One recheck called an item "NOT FIXED" from its own estimate; the builder's measuring check showed it held. Triage against evidence, not against the verdict line, caught that.
3. **Claude-only image review for likenesses.** The rule "images of real people never go to an outside provider" was cheap to keep and the Claude reviewer was thorough (it measured a prop's arc across frames).
4. **Rating up as well as down.** A reviewer MINOR (a hat that dips and then jumps 400 px between in-between frames) was a visible pop in play; rated up, sent, fixed in one render.
5. **Masked review copies plus a privacy pattern on every copy.** Zero leaks across ~30 copies. Mask before scanning, then scan the real diff of anything going to a public repo unmasked: masking hides exactly what the public-repo check needs to see.

## What went wrong, and the learning

1. **Inspection skipped before a review.** On the two arcade-fix pairs the orchestrator staged review copies straight from the builders' reports, and read the diffs and ran the suites only afterwards. Nothing was missed, but the order matters for public repos.
   *Learning:* make step 3 (inspect) a hard prerequisite for staging, e.g. the staging script refuses until a suite log exists. 2.0.0's `review.py` may be the place.
2. **Testing at the wrong sizes.** Portrait layouts were checked at full-screen phone sizes. A page that never scrolls keeps Safari's toolbars, so real viewports are about 375x553, 393x659 and 430x739. Four majors traced to this.
   *Learning:* brief real browser viewports for any page shown on phones, not device screen sizes. Worth a line in the builder agent for web UI work.
3. **Parallel builders, one shared JS scope.** Two builders each declared a top-level `BOUNCE`; git merged cleanly and the page did not boot.
   *Learning:* when parallel pairs touch files that end up concatenated or share a global scope, the orchestrator runs a syntax/boot check right after every local merge, before anything else. A post-merge integration pass by one builder (merge, run every suite, fix clashes) caught four more real clashes and is worth making standard.
4. **Checkers that pass while the page is broken.** Reviewers found, more than once, layout and motion checks that measured nothing when the page failed to boot, sampled a moment after it had passed, or counted placeholder frames as real.
   *Learning:* tests written by the builder need the same review weight as the code. A "must fail on the base commit" line in the brief is necessary but not enough: ask for an assertion that the thing measured is actually present.
5. **Design reversals mid-run.** The owner asked for "best in landscape" and then reversed to portrait after trying it on a phone. The reversal invalidated a review in flight.
   *Learning:* for anything a person sees, get it onto the owner's own device early; a phone test beats a screenshot.
6. **Messaging a builder mid-pass.** Folding review findings into a builder that was still working worked when the message said "finish and commit the current job first, then this as a separate commit, then rerun everything." Without that sentence it would have mixed passes.
7. **Platform limits hiding in "documented" numbers.** The arcade said 10 MB; uploads went through a serverless function capped near 4.5 MB. The run first shrank the page to fit, then fixed the platform (direct-to-Blob client uploads) and proved it with a 5.7 MB publish.
   *Learning:* verify a documented limit with a real request before designing around it.
8. **Edit-tool rule drift.** Builders used Python or `sed` scripts for edits three times despite the rule. Each said so in its report.
   *Learning:* the report-the-departure clause works; the rule itself didn't hold under volume. A hook may be the only real enforcement.
9. **zsh glob aborts.** Two orchestrator cleanup commands failed on an unmatched glob mid-chain. `find ... -exec` every time.

## For `/blueprint`

Not run. This job grew from one page to six feature turns; a plan cut into slices would have named the phone-viewport matrix and the shared-scope rule up front, and given the owner one place to reverse a design call. For a build of this size, start with `/blueprint` even when the first ask sounds like a one-off.

## For `/vertical`

Not run. The closest thing was the final integration pass plus a full suite run before publishing. A `/vertical` pass at the end would have been the right place for the held minors (about two dozen across pairs) and for a real-device check list.
