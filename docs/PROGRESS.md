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
- [ ] Everyone - fix the mismatches in your own part file
- [x] Phuc - tag `m2-design-freeze` pushed (after Plan audit)

## Stage 2 - Code
- [ ] Phuc - shared core (`ExperimentNode`, `ExperimentGraph`, repository, empty `NotebookService`) merged
- [ ] Phuc - own module and tests (`service.py`, `repository.py`, `tests/test_part_a.py`) and mutation check: loop check on load
- [ ] Hoang - own module and tests and mutation check: parameters locked after COMPLETED
- [ ] Anh - own module and tests and mutation check: `CycleDetectedError`, unresolved conflicts
- [ ] Trang - own module and tests and mutation check: COMPLETED needs a metric
- [ ] An - own module and tests (lineage)
- [ ] Duy - connect all modules in `NotebookService`, run all tests, tag `m3-domain-verified`

## Stage 3 - UI and demo
- [x] An - `docs/UI_LAYOUT.md` (one page) and `docs/DEMO_SCRIPT.md`
- [ ] Phuc - panel A (projects)
- [ ] Hoang - panel B (form, branch)
- [ ] Anh - panel C (merge)
- [ ] Trang - panel D (status, search)
- [ ] An - panel E (graph view)
- [ ] Duy - join the panels in `src/ui/app.py`
- [ ] Everyone - demo rehearsal, including error cases
- [ ] Everyone - one reflection paragraph
- [ ] Duy - merge the 2-page reflection and tag `m4-final-submission`
