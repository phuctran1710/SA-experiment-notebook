# Stage 2 tasks (code) - one section per person

The core is on `main`. Design files are frozen: do not edit `design/`.
If you find a design problem, write it in your PR and tell Phuc.

## Rules for everyone (read once)
1. `git checkout main`, `git pull`, then `git checkout -b <your branch>`. Never work on `main`.
2. Use your own AI coding agent (OpenCode, Codex, Gemini CLI, Claude Code, Cursor, ...). OpenCode is not required. Start a new session in the project folder and use the mode that can edit files. Write the agent and model name in `docs/AI_LOG.md`. Do not share API keys in the team. The Plan audit used GPT, so prefer Claude or Gemini for Build; if you can only use GPT, say so in your log entry.
3. Paste your prompt from below. Allow edits in `src/domain/` and `tests/`, and allow the `pytest` command. If your agent has no file access, paste the files it needs and copy the code back yourself.
4. Edit only your own stubs (comment `# Part X`) and only your own test file. Do not reorder or reformat other methods.
5. Build your test fixtures only with code that already exists (Part A): `ExperimentNode` fields, `ExperimentGraph.from_nodes`, `NotebookService.create_project`. Do not wait for another person's methods. Set a node to COMPLETED by setting its fields in the test.
6. Run `pytest -q`. Then do your mutation check (below): turn the guard off, at least one test must fail, turn it back on.
7. Add one entry to `docs/AI_LOG.md`: what the AI did, what you decided, what you changed, test result.
8. `git pull origin main` again, fix conflicts (keep the other person's version of methods that are not yours), commit, push, open a small PR. Phuc merges.
9. If the AI asks you a design question, answer it yourself or ask Phuc. Do not let the AI decide alone.

Check before the PR: `pytest -q` passes; every `TC-xx` of your part has a test named `test_tc_xx_<short_name>`; no new class or public method outside file 04.

## Common prompt (replace the capital words)
```text
Read AGENTS.md, design/04_class_diagram.puml, design/parts/part_X.md, design/06_sequence_diagrams.puml and design/07_test_plan.md.
Implement only the stubs marked "# Part X" in src/domain/ (listed below). Keep every signature as in design/04_class_diagram.puml.
Create tests/test_part_x.py with one test per row TC-X.. in design/07_test_plan.md, named test_tc_xnn_<short_name>, using tmp_path.
Build test fixtures only with Part A code (ExperimentNode fields, ExperimentGraph.from_nodes, NotebookService.create_project). Do not call stubs of other parts.
Do not add classes or public methods that are not in 04. Do not touch design/, src/ui/ or other parts' stubs.
If the design looks wrong or unclear, stop and ask me instead of deciding.
Run pytest -q and report the result.
```

## Anh - Part C (merge)
- Branch: `part-c-code`. Design: `design/parts/part_c.md`. Tests: `TC-C01` to `TC-C14` in `tests/test_part_c.py`.
- Stubs `# Part C`: `ExperimentGraph.add_edge`, `preview_merge`, `resolve_merge_parameters`; `NotebookService.preview_merge`, `merge_experiments`.
- Mutation check: remove the loop check in `add_edge`, and separately remove the unresolved-conflict check. At least one test must fail each time (TC-C09, TC-C10 or similar).

## Trang - Part D (status and search)
- Branch: `part-d-code`. Design: `design/parts/part_d.md`. Tests: `TC-D01` to `TC-D15` in `tests/test_part_d.py`.
- Stubs `# Part D`: `ExperimentNode.start`, `record_metric`, `complete`, `abandon`; `GraphSearchEngine.search`; `NotebookService.start_experiment`, `record_metric`, `complete_experiment`, `abandon_experiment`, `search_experiments`.
- Mutation check: remove the "at least one metric" check in `complete`. TC-D04 or the related test must fail.

## An - Part E (lineage)
- Branch: `part-e-code`. Design: `design/parts/part_e.md`. Tests: `TC-E01` to `TC-E07` in `tests/test_part_e.py`.
- Stubs `# Part E`: `ExperimentGraph.ancestors`, `descendants`; `NotebookService.get_lineage`. Lineage also uses the `Lineage` class in `src/domain/lineage.py`.
- Mutation check: remove the "no open project" check in `get_lineage`. TC-E07 must fail. Also try removing the unknown-node check: TC-E04 must fail.

## Phuc - Part B (replaces Hoang)
- Branch: `part-b-code`. Design: `design/parts/part_b.md`. Tests: `TC-B01` to `TC-B10` in `tests/test_part_b.py`.
- Stubs `# Part B`: `ExperimentGraph.copy_for_update`, `add_node`; `ExperimentNode.branch_child`, `update_parameters`; `NotebookService.record_experiment`, `branch_experiment`, `update_experiment_parameters`, `_validate_parameter_rows`.
- Mutation check: remove the parameter lock (COMPLETED or ABANDONED) in `update_parameters`. TC-B08 and TC-B10 or similar must fail.

## Duy - tests, evidence and report
Work while the others code. Do not touch `design/` or `src/`.
1. Interview evidence: the handout asks for 20 minutes. The current recording is 6 min 31 s. Record more with the real user and put the notes in your evidence file (or tell the team what you decide).
2. Report: write the outline of the 2-page reflection. The final text is Stage 3.
3. After all four PRs (B, C, D, E) are merged: `git pull`, run `pytest -q` for all tests, send each failure to its owner, then tag `m3-domain-verified` when everything passes.
4. Check `git diff m2-design-freeze main -- design/` and explain every difference in `docs/AI_LOG.md` (there is one wording change in `01_problem_brief.md`).

## Phuc - before Stage 3
After Part B: review each PR for names matching file 04, then check `AI_LOG.md` entries are complete.
