# Progress Board

How to use: when you finish a step, change `[ ]` to `[x]` in your own line and commit it with your own Pull Request.
If you are blocked, write "blocked: <why>" at the end of your line and tell the group on Line.
Phuc checks this board after each step and messages the people who have not ticked yet.

## Stage 1 - Design
Done when all five `design/parts/part_x.md` files are on `main`.

- [x] Phuc - `design/parts/part_a.md` (UC-01, CRC, methods, sequence, TC-A01 to A14, decisions D1-D4)
- [x] Phuc (for Hoang) - `design/parts/part_b.md` final (baseline check, ABANDONED lock, TC-B10, `next_node_id` skips `reserved_ids`)
- [ ] Hoang - read `design/parts/part_b.md` and comment if anything is wrong
- [x] Anh - `design/parts/part_c.md` (UC-03 Merge, CRC, methods, sequence, tests) in PR #13
- [x] Anh - split PR #13: design and docs to `main`, code stays on `part-c`
- [x] Trang - `design/parts/part_d.md` (UC-04, UC-06, CRC, SD, TC-D01 to D13, state diagram)
- [x] Trang - answer the review points on `part_d.md`, then update the file
- [x] An - `design/parts/part_e.md` (move UC-05 and CRC; add the sequence diagram and test rows TC-E)
- [x] Duy - finish `design/01_problem_brief.md`

## Stage 1b - Merge and freeze (Duy)
- [x] Files 02 to 07 are in sync with the five part files; commit `M1: Problem brief, Use Cases, CRC` (Phuc)
- [x] Phuc - Plan-mode audit done (GPT-6.2 Sol Pro); real mismatches fixed, rest logged in docs/AI_LOG.md
- [x] Part files synced with the shared design (Phuc fixed the audit findings)
- [x] Phuc - tag `m2-design-freeze` pushed (after Plan audit)

## Stage 2 - Code
Order: the core first (everyone waits), then all parts in parallel, then Duy runs all tests. `design/` is frozen.

**Step 1 - Phuc builds the core** (see `docs/CORE_BUILD_PLAN.md`)
- [x] Phuc - OpenCode Build (Claude Sonnet 5.5) creates the core and `tests/test_part_a.py`
- [x] Phuc - core checked against file 04, 16 tests pass, mutation check done (TC-A09)
- [x] Phuc - core merged to main; team told "Core is on main, pull now"

**While waiting (everyone, no code yet):** read your own `design/parts/part_x.md`, list your stubs (`# Part X`), read `AGENTS.md` and `docs/CORE_BUILD_PLAN.md` rules.

**Step 2 - In parallel, after the core is on main.** Each owner: pull `main`; run OpenCode Build for **own stubs and own test file only**; run `pytest -q` on own tests; do the mutation check; add a line to `docs/AI_LOG.md`; open a small PR; pull `main` again before merging.
- [x] Hoang's Part B (done by Phuc, merged, 26 tests pass) - stubs `# Part B`, `tests/test_part_b.py`; mutation: parameters locked after COMPLETED or ABANDONED
- [x] Anh - stubs `# Part C`, `tests/test_part_c.py`; mutation: `CycleDetectedError`, unresolved conflicts
- [x] Trang - stubs `# Part D`, `tests/test_part_d.py`; mutation: COMPLETED needs a metric
- [x] An - stubs `# Part E`, `tests/test_part_e.py` (lineage); mutation: remove the active-project check, TC-E04 or TC-E07 must fail

**Step 3 - Duy**
- [x] Duy - after all PRs are merged: run all tests, send failures back to the owner, tag `m3-domain-verified` (tagged by Phuc)
- [x] Duy - prepare interview evidence (20 minutes needed) and the report outline while waiting (team keeps the 6 min 31 s interview; outline in docs/REFLECTION_OUTLINE.md)

## Stage 3 - UI and demo
- [x] An - `docs/UI_LAYOUT.md` (one page) and `docs/DEMO_SCRIPT.md`
- [x] Phuc - panel A (projects)
- [x] Hoang - panel B (form, branch) (written by Phuc)
- [x] Anh - panel C (merge)
- [x] Trang - panel D (status, search)
- [x] An - panel E (graph view)
- [x] Duy - join the panels in `src/ui/app.py`
- [ ] Everyone - demo rehearsal, including error cases
- [x] Everyone - one reflection paragraph
- [ ] Duy - merge the 2-page reflection and tag `m4-final-submission`
