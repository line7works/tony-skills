# Ideas, parked
> Subject to change. Nothing here is set in stone.

Notes so an idea survives the gap between projects. Nothing here is
scoped, planned, or committed work. An entry becomes real only by going
through the loop like anything else: `/precon` for the scope doc, then
`/blueprint`. Append with a dated line; move an entry out when it starts.

## Memory sweep and instruction-file cleanup

- 2026-09-16 · Tony · a skill that cleans up accumulated agent memory,
  and a companion pass for `AGENTS.md` files. Wait until the current
  large project is done, then build it.

  **What prompted it.** A memory sweep run by hand across one project's
  memory directory found eight files, of which three were actively wrong
  in ways a fresh session would have acted on: they asserted the repo had
  no git remote long after it had one, and named process ids and line
  counts that were dead within days. The facts worth keeping were a
  different kind entirely: a decision the user made, a correction he
  gave, a ceiling somebody measured.

  **The rule that fell out**, and the thing the skill would enforce: a
  memory earns its slot only if it cannot be re-derived by a command. A
  process id, a branch tip, a file's line count, and a pass/fail count
  are all one command away and all rot. A ruling is not.

  **Shape to consider.** Read every memory file, verify each factual
  claim against the machine rather than against another memory, and
  report findings before changing anything: what is wrong, what is stale
  by design (a line number, an offset), what is a snapshot that should
  never have been written, and what is durable and should be lifted out
  before its file is deleted. Deletions on the user's word, not the
  skill's. Rewrite internal links so none dangle afterward.

  **The `AGENTS.md` companion** is the same audit against a different
  target: an instruction file accumulates claims that were true when
  written, and nothing in a normal session goes back to check them.
  Same output shape, same report-before-acting gate.
