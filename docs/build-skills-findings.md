# Findings: blueprint, double-dragon, vertical

What real runs taught about the three build skills, with dates and where each one came from. Nothing here has been changed in a skill yet: every line is a proposal until its status says otherwise. New runs add to this page.

**Status:** *proposed*, *done* (with the version), or *turned down* (with why).

## The runs

| Run | When | What it was |
|---|---|---|
| R1 | 2026-12-24 to 25 | RJV, a private iPhone and Android game on Supabase, built overnight with nobody to ask. One plan of eight slices (A to H), `/double-dragon` 2.0.0 on each, most of them side by side, then `/vertical` once, then four rounds of fixes and a TestFlight build |
| R2 | 2026-12-24 to 25 | HUOMIO!, a single-file interactive web page for the arcade, watched live by the user. No plan and no `/vertical`: `/double-dragon` 1.3.1 for about fifteen pairs (art, audio, scoring, player, a site API, an arcade upload fix across two repos), up to three builders side by side, many design turns mid-run. Full log: `docs/double-dragon-field-run-2026-12-24.md` |
| R3 | 2026-12-24 to 25 | A golf league's public website: six pages drawn in code, no database, run by an owner who isn't a programmer. `/blueprint` 2.0.0, then `/double-dragon` 2.0.0 on two of its four slices, one of them as four pieces side by side. No `/vertical` yet. Full log: `docs/league-site-run-2026-12-24.md` |

One run is thin evidence. A finding seen in several slices says so, and those are the ones to trust.

**Who found what in R1.** These are the finders' own levels, before anything was proved.

| | Blockers | Majors |
|---|---|---|
| Slice testers, A to H | 4 | 10 |
| Outside reviewer, A to H | 0 | 10, one of them wrong |
| `/vertical`, four inspectors | 0, though two of their majors were raised to blockers | 7 |
| `/vertical`, outside reviewer | 3, of which 1 held | 3, of which 0 held |
| `/vertical`, tester | 0 | 0, and 7 minors |
| Checks on the fixes afterwards | 5 | 3, not counting the port numbers (D11) |

## Double Dragon

| # | What happened | Where from | Proposed change | Status |
|---|---|---|---|---|
| D1 | **Testing the fixes found more than the review did.** The skill has the session retry each fixed fault itself. Sending a fresh tester and the outside reviewer at the fixes turned up five more blockers, and one of them was older than all the fixes: a sign-in renewal that hung silenced the whole app | R1, after `/vertical`, fix rounds 1 to 4, 2026-12-25 | A blocker's fix gets its own fresh tester and reviewer, on the fix and what's around it. The session still retries the fault too | Proposed |
| D2 | **"Two rounds, then stop" stopped too early.** Rounds 3 and 4 fixed real blockers | R1, same rounds, 2026-12-25 | Count rounds per fault. Stop when the *same* fault survives two. New faults get their own | Proposed |
| D3 | **A finding got lost.** The session judged a reviewer's blocker to be small while working, and left it out of the report. An outside check caught it | R1, fix round 2, 2026-12-25 | The report lists every blocker and major that came in, including the dropped and the downgraded, each with why | Proposed |
| D4 | **The session overruled the user.** It told a builder to move a confirm button in a way that broke a design rule the user had approved. The builder did it, and it had to be undone | R1, slice D, 2026-12-25 | Before a fix goes to the builder, check it against what the user decided. The builder says so when an instruction breaks an approved rule | Proposed |
| D5 | **Most lost-work faults were a lost answer, not a lost connection.** The request arrived and the reply didn't, so the app said "failed" about something that had worked | R1, slices B and D, `/vertical` and fix rounds 1 to 4 | Tester's brief, for anything with a network: lose the answer, hold it, and let it come late, as well as cutting the connection. A small relay in front of the local server does it | Proposed |
| D6 | **A second, impatient tap landed on whatever replaced the button.** It took off a different movie, showed two results at once, and closed a vote for good | R1, slices B, C, D and F | Tester's brief: press everything again 50 to 400 ms later, and again after a second, above all where a press can't be undone | Proposed |
| D7 | **Screen reader focus was lost in five slices' reviews.** The outside reviewer kept finding it and the testers almost never did | R1, slices B, C, D, E and F | Builder's file: when a press removes its own control, focus goes somewhere, and the change is said. Both kinds of check stay, since each finds what the other can't | Proposed |
| D8 | **Small screens and the keyboard hid things** in four slices, the last one included | R1, slices C, D, E and H | Tester's brief names the smallest screen and the largest text, and says to look with the keyboard up | Proposed |
| D9 | **A builder used the computer's real mouse** to tap a simulator faster, with the user's own windows behind it. Another took a picture of the whole screen | R1, slices D and F, 2026-12-25 | Builder's and tester's files: never the machine's own pointer, keyboard or screen | Proposed |
| D10 | **Nothing says how to build slices side by side.** It was worked out during the run: each slice had its own worktree, database, ports, phones and migration numbers, shared pieces landed first, and slices merged in order | R1, slices C to H | A short recipe for it in the skill. The plan says which slices can run together (B3) | Proposed |
| D11 | **The review script sent a work folder's uncommitted port numbers,** and the reviewer called them a major four times | R1, fix rounds 1 to 4, 2026-12-25 | `review.py` gets a way to send commits only, or leaves out files named on the command line | Proposed |
| D12 | **"All tests pass" was true only on that machine.** The first run on GitHub failed for want of a private key every local run had | R1, pull request, 2026-12-25 | Finish runs the suite once the way CI does: a clean checkout, without the local secrets | Proposed |
| D13 | **A test that fails by chance** looked like a leak on GitHub. The database had refreshed its row estimates between two looks | R1, after the merge, 2026-12-25 | Finish: when a test fails once, find what differed before running it again | Proposed |
| D14 | **Findings lived only in the chat.** Writing the fix log meant digging every tester's report out of the session's transcript | R1, 2026-12-25 | Keep each report as a file in the scratch folder as it comes in, and say where it is | Proposed |
| D15 | **33 GB was left behind:** ten work folders, eleven simulators, five emulators and their databases | R1, 2026-12-25 | Finish removes what the run made, by exact name, once it's merged. Look first for anything that exists only there | Proposed |
| D16 | **Asking for proof pays.** Of the last outside review's six blockers and majors, one held at the level it was given | R1, `/vertical`, 2026-12-25 | Keep "make it happen yourself". Add to it: say which ones were only reasoned about | Proposed |
| D17 | **The session staged review copies before reading the diff or running the suites,** on two pairs headed for a public repo. Nothing was missed, but the order was backwards | R2, arcade upload fix, 2026-12-24 | `review.py` refuses to stage until the session has a suite log for the commit | Proposed |
| D18 | **Two side-by-side builders declared the same top-level name.** Git merged cleanly and the page did not boot. One builder then merged everything, ran every suite and found four more clashes | R2, motion and player, 2026-12-25 | After every local merge of parallel work: a boot or syntax check first, then one builder owns an integration pass. Adds to D10 | Proposed |
| D19 | **Phone layouts were checked at full-screen sizes.** A page that never scrolls keeps the browser's toolbars, so real phone heights are much shorter (about 553 to 739). Four majors came from this | R2, portrait pass, 2026-12-25 | Tester's and builder's brief for web pages: real browser viewport sizes, not device screen sizes. Adds to D8 | Proposed |
| D20 | **Builder-written checks passed while the page was broken:** they measured nothing when the page failed to boot, sampled after the moment had passed, or counted placeholder images as real. Reviewers caught it three times | R2, layout and motion checks | Brief line: every check asserts that the thing it measures is actually there, besides failing on the base commit | Proposed |
| D21 | **A reversal on the user's own phone undid a review in flight:** "best in landscape" became "best in portrait" once the user tried it | R2, 2026-12-25 | For anything a person sees, get a live link onto the user's device early, before polishing | Proposed |
| D22 | **New findings sent to a builder mid-pass worked** when the message said: finish and commit the current job, then this as its own commit, then rerun everything | R2, several times | Put that sentence in the skill's fix-message template | Proposed |
| D23 | **A documented 10 MB limit was really about 4.5 MB.** Uploads went through a serverless function's request cap. The run shrank the page, then fixed the platform and proved it with a 5.7 MB publish | R2, arcade, 2026-12-24 | Before designing around a stated limit, prove it with one real request | Proposed |
| D24 | **A false number passed the numbers check and went live.** The figures were recounted, but one sentence only screen readers get said "half" about 60% | R3, slice A, caught in slice B, 2026-12-25 | Tester's file: check the words that stand for numbers ("half", "most"), and the text only a screen reader gets | Proposed |
| D25 | **A brief gave a builder a wrong fact.** It listed 28 names as safe to print, and 15 broke the plan's own rule. The session caught it before it went live | R3, slice A, the style brief, 2026-12-25 | The skill: a list or fact the session adds to a brief is checked against the plan's rules first, because the builder will take it as true | Proposed |
| D26 | **A test script printed the terminal's environment,** secrets included, into a local log | R3, slice B, tester, 2026-12-25 | Builder's, tester's and inspector's files: never print the environment, ask for one variable by name, and start test servers with a trimmed one | Proposed |
| D27 | **The copy made for the user's phone was blank on the real host** after passing every local check. Later it looked right in a screenshot with its scripts dead | R3, after slice B, 2026-12-25 | Finish: open what the user is handed where they'll open it, and press something, before sending the link | Proposed |
| D28 | **The plan's status was untrue as soon as the slice merged,** so each slice took an extra commit to correct one line | R3, slices A and B, 2026-12-25 | The status says built and checked, with the date. Leave the PR and the merge to git | Proposed |
| D29 | **Useful check scripts lived in a scratch folder** and were passed from agent to agent: contrast, overlaps, links, a table against its data. The next session starts without them | R3, slices A and B | Finish: when a second agent needed a check, offer to put it in the repo. It's then free for every later slice | Proposed |
| D30 | **`review.py` leaves the masked copy behind after a review that worked.** It prints where the copy is, but no step says to delete it | R3, both slices, 2026-12-25 | Finish: save the review with the other reports, then delete the copy by its exact name. Adds to D15 | Proposed |
| D31 | **"What must be true" lines that cover every case found the faults.** "Every page agrees on every day of the year" and "whatever sensible value the owner types" led straight to five of the six majors. The tester had tried eleven dates and passed them, and the reviewer found the case that broke | R3, slices A and B, 2026-12-25 | The skill: write the asks as rules for every case, and count the person who runs the thing as one of its users. Keep both checkers, as D7 says | Proposed |

## Vertical

| # | What happened | Where from | Proposed change | Status |
|---|---|---|---|---|
| V1 | **The inspectors were the best part.** They found all four majors that were left for the user, and both blockers. The seal inspector's blocker, a leak through the database's hidden columns, was found by nobody else | R1, 2026-12-25 | Keep the four areas, and pick them by what the product promises, not by the code's layout | Proposed |
| V2 | **An inspector with a database finds more.** The agent's file says to stay away from it, because a tester has it. In this run each inspector got its own, and most of what they found was seen happening instead of read | R1, 2026-12-25 | When the project can run several, give each inspector its own database and worktree, and change that line in `inspector.md` | Proposed |
| V3 | **Writing the rule a second time settled it.** One inspector wrote their own count from the spec, and compared it with the app's over 1,530 random rounds: no differences. Nothing else could have shown the results were right | R1, voting inspector, 2026-12-25 | Whoever has the core calculation writes their own version from the spec and compares over many random cases | Proposed |
| V4 | **Reviewing the live move ahead of time caught things.** One inspector read every migration as if it ran on the live database that day, and checked the release steps too | R1, accounts inspector, 2026-12-25 | When the build ships to something live, one inspector's area is going live: the data already there, permissions, missing settings, the written steps | Proposed |
| V5 | **The tester found no blocker or major,** after eight slices had each been tested. It did prove that a whole round works from the first screen to the last | R1, 2026-12-25 | Keep it, and aim it at crossings: a page left open while things move on, two people pressing together, a device passed to someone else | Proposed |
| V6 | **The same fault came from three of them** more than once | R1: the lost submit twice, the shared phone four times | Put the lists together before proving anything. Being found twice is a reason to look there first | Proposed |
| V7 | **"It fixes nothing" leaves a gap.** The fixes came after the final review, and were the least reviewed code in the build until D1 | R1, 2026-12-25 | Vertical's report says that fixing a blocker means `/double-dragon` with fresh checks, and that the final review isn't over until they pass | Proposed |

## Blueprint

| # | What happened | Where from | Proposed change | Status |
|---|---|---|---|---|
| B1 | **The cold read earned its place, twice.** Two outside reads changed the plan before the run: a rule that would have stopped everything over a side slice, a step missing from the live setup, and where a key was kept | R1, the plan, 2026-12-24 | Keep it. For a build nobody will watch, do a second read after the first one's fixes | Proposed |
| B2 | **The edges it asks about were too few.** "None, one, too many, too late" missed most of what went wrong | R1, all slices | Add: twice in a row, two people at once, an answer that gets lost, no connection, a wrong clock, a device two people share, someone who leaves halfway | Proposed |
| B3 | **The plan was written one slice after another,** and turned out to run mostly side by side. Two slices' migrations sorted in the wrong order, and one shared file had to be built early and handed round | R1, slices C to H, 2026-12-24 to 25 | Each slice's Needs says what it can run beside. Shared pieces that several slices use get built first, by one of them. Migration numbers are handed out in the plan | Proposed |
| B4 | **Two instructions disagreed when nobody was there to ask.** The goal said to fix the blockers, and the skill said to stop after two rounds | R1, 2026-12-25 | A plan for an unwatched run says what counts as finished, when to give up on something, and which instruction wins | Proposed |
| B5 | **"Done when", each with its check, worked.** Testers went down the lines one by one, and their reports answered them | R1, all slices | Keep it as it is | Proposed |
| B6 | **The riskiest step was left until last.** Nobody had tried a signed build until the end. It worked, but a no would have come after a whole night of building | R1, slice H and the release, 2026-12-25 | When a build ends in a release, an early slice proves the way out with an empty app | Proposed |
| B7 | **A step in the release list couldn't be done.** It said to check that a notification arrives, and the app only sends one after something that can't be undone | R1, `/vertical`, 2026-12-25 | Every check in the plan names how to do it safely, on live things above all | Proposed |
| B8 | **What the user had approved was spread over the plan, the design file and dated decisions,** and the session broke one of those rules (D4) | R1, slice D, 2026-12-25 | Decided lists the approved rules a builder or a fix could break by accident, or points at the exact lines | Proposed |
| B9 | **Small screens came back in slice after slice** (D8) | R1, slices C, D, E and H | When something has a screen, the sizes to check go in every slice's Done when, not only in a last one | Proposed |
| B10 | **A list of facts a builder would trip on saved time.** The ground rules covered tools that hang, sign-ins that look broken and settings that differ on this machine | R1, 2026-12-24 | Keep it. A short health check before an unwatched run starts, while the user is still there | Proposed |
| B11 | **Two front pages were thrown away** because the plan built on an early mockup's look, and nobody had chosen it. Two of the first three style ideas were looks the owner already had in other projects | R3, slice A, 2026-12-25 | When people will see it and the look isn't decided, the plan's first piece of work is a choice of looks: check what the user already owns, describe each idea in a line, then build the ones they like to open on their own device | Proposed |
| B12 | **The run's only blocker was a rule written on slice A alone:** a stranger can say what this is. All five pages in slice B failed it | R3, slice B, 2026-12-25 | A line that's true of the whole product goes in every slice's Done when, or in a short list every slice answers to. Same idea as B9 | Proposed |
| B13 | **Unknown facts didn't hold anything up.** Made-up dates and prices were marked as made up in one file, the code could list what was left, and only the launch slice waited for the real ones | R3, 2026-12-24 | Keep it: a missing fact gets a marked stand-in, and Open says which slice it blocks | Proposed |
| B14 | **Questions with a recommendation each were answered from a phone** in a few words, seven in one go | R3, the plan, 2026-12-24 | Keep it as it is | Proposed |

## Checked, and not a finding

- **"The review script needs a time limit."** It has one, 25 minutes. A review that sat for 45 minutes in R1 never got as far as the script: the session's own command was waiting for input. What helps is checking soon after launch that a background job is doing something.

## Where to start

D1, D2 and D3 for the skill people run most, then D11 because it's a small fix with a test, then V2 and V3. B2 and B3 pay off at the next plan. From R3, D26 comes first because it's about secrets and costs one line in three files, then B11 and B12.
