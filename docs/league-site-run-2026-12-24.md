# Blueprint and Double Dragon field run: a league website, 2026-12-24 to 25

A log and the learnings from planning and building one public website, start to finish. This is run **R3** in `docs/build-skills-findings.md`, which holds the proposed changes (D24 to D31, B11 to B14).

**Scope note.** `/blueprint` 2.0.0 and `/double-dragon` 2.0.0 ran. **`/vertical` did not:** two of the plan's four slices are done, and it's meant for a finished build. What's said about it below is a suggestion, not something seen.

## The job

The Par Guys League's new website: six pages and a lost-page screen, drawn in code as one golf hole seen from the air. Next.js on Vercel, no database. The owner isn't a programmer, and runs the site by changing one settings file through Claude Code. He was around for all of the planning and dropped in during the build, mostly from a phone.

## Log

Times are the clock on the wall, session overhead included.

| Step | When | What happened |
|---|---|---|
| `/blueprint` | 22:44 to 23:28 | Seven lettered questions in one batch, then a second, smaller batch. A cold read by a model from another lab. Four slices |
| Slice A, shared base | 23:44 to 00:12 | One builder: settings, event and points helpers, tests |
| Slice A, two front pages | 00:13 to 00:23 | Two builders side by side. **Both thrown away:** the owner asked to pick a style first |
| Slice A, three styles | 00:23 to 01:45 | Three builders. Two of the three ideas were turned down on their descriptions and replaced. Each finished one got a round of notes. The owner opened them on a phone and picked one |
| Slice A, the real page | 01:55 to 02:30 | The builder who made the chosen style built the page |
| Slice A, checks | 02:31 to 02:46 | Tester and outside reviewer together |
| Slice A, fixes | 02:47 to 03:20 | One round, then the session retried each fault. Merged on the owner's word |
| Slice B, four pieces | 03:53 to 04:25 | Four builders side by side, on a base with a stand-in for the one part they shared |
| Slice B, checks | 04:26 to 04:51 | Tester and outside reviewer together. The reviewer took about 6 minutes, the tester about 24 |
| Slice B, fixes | 04:52 to 05:32 | One round, two builders split by file. The session retried each fault on the joined code. Merged on the owner's word |

**Who found what,** at the finders' own levels:

| | Blockers | Majors | Minors |
|---|---|---|---|
| Slice A, tester | 0 | 4 | 8 |
| Slice A, outside reviewer | 0 | 0 | 4 |
| Slice B, tester | 1 | 1 | 8 |
| Slice B, outside reviewer | 0 | 1 | 1 |

None of the faults sent to a builder turned out to be wrong. Neither slice needed a second round. The session's own read of Slice A added one more that mattered: the main button waited for an animation before opening its link.

## What held up

1. **The tester and the reviewer found different things.** In Slice B the tester tried eleven dates, found the pages agreed, and listed the calendar under "held". The reviewer read the same code and found the one day they didn't: an event's own day with sign-up still marked open. Only one fault, the year in a preview picture, was on both lists.
2. **"What must be true", written as a rule for every case, is what got broken.** "Every page agrees about it on every day of the year" led the reviewer to that fault. "Whatever sensible value he types, every page stays right" led the tester to all four of Slice A's majors.
3. **Testing as the owner, not only as a visitor.** The page was fine for visitors. It broke when someone typed an ordinary long name, pasted a link from a phone's Share button, or left `https://` off an address. The build now stops on slips like these and says what to type.
4. **Four builders side by side, one conflict.** The shared part landed first as a stand-in, each piece had its own folder and port, and every page kept to its own files. The only conflict in the run was a generated picture. The fix was to generate it again from the joined code, not to choose a side.
5. **The questions were quick to answer.** Every one had a recommendation, so "all a" would have been a full reply. The owner answered from a phone in a few words each.
6. **Made-up values, marked as made up.** The real dates and prices weren't known. Every stand-in is marked in the settings file, the code can list what's left, and only the launch slice waits for them. Nothing else had to stop.
7. **Masking the plan before the cold read** changed the project's and the owner's names too, so it went out without saying whose it was.

## What went wrong, and the learning

1. **Two pages were built before anyone had chosen a look.** The plan took its look from an early mockup and had Slice A deliver two versions of it. The owner then asked for three different styles, and both pages were thrown away.
   *Learning:* a mockup nobody objected to isn't a decision. If people will see it, the first thing built is a choice of looks, opened on the owner's own device (B11).
2. **Two style ideas were ones the owner already had elsewhere.** The session went by his general taste. He wanted something none of his projects used.
   *Learning:* read the looks he already owns first, and describe the ideas in a line each before anyone builds them (B11).
3. **The rule that mattered most was only written on one slice.** "A stranger can say what this is" was a line in Slice A and not in Slice B. All five new pages failed it, and it was the run's only blocker. People get sent links to inner pages.
   *Learning:* a line that's true of the whole product goes in every slice (B12).
4. **A false number went live.** Slice A's tester recounted the figures and passed them. One sentence, written only for screen readers, said "half" about 60%. Slice B's tester caught it when the same sentence appeared on a page.
   *Learning:* the numbers check covers words as well as figures ("half", "most", "twice"), and the text only a screen reader gets (D24).
5. **The session handed out a wrong fact.** Its brief listed 28 names as nicknames that were safe to print. Fifteen were people's real first or last names, which the plan ruled out. The session caught it before anything went live, but the builder had no way to know.
   *Learning:* builders treat the brief as true. Check a list against the plan's own rule before it goes in a brief (D25).
6. **A test script printed the terminal's environment** into a log on the owner's machine, secrets included. Nothing left the machine, but the keys had to be treated as exposed.
   *Learning:* agents never print the environment, and test servers start with a trimmed one (D26).
7. **The copy made for the owner's phone was blank.** It passed every local check. On the real host its scripts didn't run, and once it did draw, it still looked right in a screenshot with every button dead.
   *Learning:* open what the user will be handed in the place they'll open it, and press something (D27).
8. **The plan's status went stale the moment it merged.** "Waiting for the PR" was untrue a minute later, so each slice needed an extra commit just for that line.
   *Learning:* the status says what's built. Git already knows what's merged (D28).
9. **Useful checks live in a scratch folder.** Measuring contrast behind words, finding overlaps, following every link and matching the standings to the data were each a small script, and several were passed from one agent to the next. The next session starts without them.
   *Learning:* when a second agent needs a check, offer to keep it in the repo (D29).
10. **Leftovers.** A work folder for every piece, masked review copies in the temporary folder, and 43 MB of design drafts. The work folders were removed at the end. The review script keeps a copy it has sent and says where, but no step says to delete it (D30).

## What this says about earlier findings

- **D1 (a blocker's fix gets fresh checks): no evidence either way.** The session retried the faults itself, as 2.0.0 says, and has found nothing wrong since. The blocker was missing words, which is easy to retry. The fixes had no fresh pair of eyes, so this isn't proof they were clean.
- **D2 (two rounds):** never reached.
- **D10 and D18 (building side by side):** the recipe worked again, this time inside one slice: a shared stand-in first, a folder and a port each, then a full check on the joined code.
- **D14 (keep reports as files):** the session's memory was summarized at least nine times during the build. The briefs, fix lists and reviewer's reports survived as files. The testers' reports lived only in the chat, and had to be dug out of the transcript to write this page.
- **D21 (get it onto the user's device early):** supported. One look on a phone settled the style.
- **B1 (the cold read):** supported. It found a "no database" plan that quietly needed to remember things, a question filed under Slice C that really blocked Slice A, and a points rule kept in two places that could have disagreed.

## For `/vertical`

It's due once the launch slice is done. Three areas look worth an inspector: a join request on its way to the app and the inbox when one of them fails, everything that changes on the day the address moves, and the settings file with every ordinary slip the owner could make.
