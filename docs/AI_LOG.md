# AI Usage Log

Write one entry for every AI session (OpenCode Plan/Build, Claude, Copilot).
This log shows we understand what the AI did. It is also the raw material for the 2-page reflection.

## Template
```
### YYYY-MM-DD - <member> - <tool and model> - <Plan / Build / Chat>
- Goal:
- Prompt (short):
- Files changed:
- How I checked it (tests run, diff read, compared with UML):
- Problems found and fixed (/undo used?):
- Design change needed? (if yes: commit "design: ..." with the reason)
```

## Entries

### 2026-12-13 - Phuc - Claude (chat assistant) - Chat
- Goal: Part A design files and the repository skeleton. No code.
- Prompt (short): "Plan and draft Part A (UC-01 Manage Projects, saving and loading). Explain every step."
- Files changed: AGENTS.md, README.md, design/01-07 (Part A sections), docs/*, sample_projects/.
- How I checked it: read every file; checked that class, method and exception names are the
  same in the class diagram, sequence diagrams, CRC cards and test plan. See docs/PART_A_EXPLAINED.md.
- Design change needed: no (before M2).
- Human check: previewed all .puml files in VS Code, no syntax errors.

### 2026-12-14 - An - Claude Code (Claude Opus 5.5) - Chat
- Goal: M1 for Part E: UC-05 Explore Lineage, CRC cards for the lineage methods, traceability row R10. No code.
- Prompt (short): "Finish all my tasks for the current phase, then show me before uploading."
- Files changed: design/02_use_cases.md (UC-05), design/03_crc_cards.md (Part E cards),
  docs/TRACEABILITY.md (R10), docs/AI_LOG.md.
- How I checked it: followed the UC-01 template; used only existing names (`NodeNotFoundError`,
  `parent_ids`, `child_ids`, `ExperimentGraph`, `NotebookService`); checked the flows against the
  sample project (E004 has two parents and a shared ancestor E001; E005 is a second root).
- Problems found and fixed: none yet. New names (`get_lineage`, `ancestors`, `descendants`, `Lineage`)
  are proposals and must be confirmed by Hoang before M2.
- Design change needed: no (before M2).
- ### 2026-12-16 - Hoang (Member B) - ChatGPT - Chat
- Goal: Prepare the design for UC-02 Record & Branch Experiment.
- Prompt (short): Align Member B's design with the team's Part A examples and shared conventions.
- Files changed: 02_use_cases.md, 03_crc_cards.md, 04_class_diagram.puml, 06_sequence_diagrams.puml, and 07_test_plan.md.
- How I checked it: Compared the draft with the supplied design files and reviewed the edits on part-b.
- Design change needed: Confirm the proposed method signatures and parameter-lock rules in the team review. OpenCode Plan Mode is pending.

### 2026-12-20 - Anh (Part C) - Codex - Chat
- Goal: Document UC-03 using the researcher's merge example and Anh's choices for unresolved conflicts.
- Files changed: `design/parts/part_c.md`, `docs/AI_LOG.md`.
- How I checked it: Compared the E002, E003 and E004 sample files with the example, and checked the flow against the problem brief, shared use cases and file format.
- Design review pending: Parameter keys missing from some parents, parent status eligibility, and identification of stale selections after a project switch.

### 2026-12-20 - Anh (Part C) - Codex - Chat
- Goal: Map the agreed UC-03 flow to CRC responsibilities and combine the graph duties described by Parts A, B and E.
- Files changed: `design/parts/part_c.md`, `docs/AI_LOG.md`.
- How I checked it: Mapped UC-03 steps and exception flows to the CRC cards, and compared graph and service responsibilities with the shared UML, existing CRC cards and Part A's reserved-ID decision.

### 2026-12-20 - Anh (Part C) - Codex - Chat
- Goal: Record Anh's decision to inherit a parameter when its supplied values agree and start the UC-03 method inventory.
- Files changed: `design/parts/part_c.md`, `docs/AI_LOG.md`.
- How I checked it: Updated the use case and graph CRC together, and compared the reused signatures and exceptions with the shared class diagram.
- Design review pending: Parent status eligibility, preview context after switching projects, and the new preview and confirmation signatures.

### 2026-12-20 - Anh (Part C) - Codex - Chat
- Goal: Record Anh's decision to restrict UC-03 parents to `COMPLETED` experiments.
- Files changed: `design/parts/part_c.md`, `docs/AI_LOG.md`.
- How I checked it: Traced the eligibility guard through the Use Case, CRC, preview and confirmation contracts, and checked the statuses in the E002, E003 and E004 sample files.
- Design review pending: Preview context after switching projects and the new preview and confirmation signatures.

### 2026-12-20 - Anh (Part C) - Codex - Chat
- Goal: Record Anh's decision to cancel merge previews on successful project switches and draft the method signatures.
- Files changed: `design/parts/part_c.md`, `docs/AI_LOG.md`.
- How I checked it: Traced successful switch, failed open and stale confirmation against Part A's project activation flow and the UC-03 CRC cards.
- Design review pending: Proposed signatures, project revision integration with Part A and the exception types for E4, E7 and E8.

### 2026-12-20 - Anh (Part C) - Codex - Chat
- Goal: Record Anh's decision to use three dedicated exception types and express the agreed Preview and Confirm flows as sequence diagrams.
- Files changed: `design/parts/part_c.md`, `docs/AI_LOG.md`.
- How I checked it: Compared the method messages with the shared or proposed signatures, traced the exception branches back to UC-03, and rendered both diagrams locally with PlantUML.
- Design review pending: Integration of UC-03 signatures and exceptions into the shared class diagram, and project revision integration with Part A.

### 2026-12-20 - Anh (Part C) - Codex - Chat
- Goal: Turn the agreed UC-03 Main Flow, Alternative Flows and Exception Flows into domain test rows and demo checks.
- Files changed: `design/parts/part_c.md`, `docs/AI_LOG.md`.
- How I checked it: Matched TC-C01 to TC-C14 to the UC-03 flows, distinguished the live edge guard from Part A's load-time cycle check, and mapped both mutation checks to their expected failures.

### 2026-12-20 - Anh (Part C) - Codex - Chat
- Goal: Consolidate the CRC cards from Parts A–E into the shared file.
- Files changed: `design/03_crc_cards.md`, `docs/AI_LOG.md`.
- How I checked it: Covered UC-01 through UC-06, deduplicated cards for shared classes, and traced responsibilities to the part designs and shared Class Diagram.
- Design review pending: Carry the reserved-ID, merge, lifecycle, lineage and search contracts into the shared Class Diagram during integration.

### 2026-12-20 - Anh (Part C) - Codex - Chat
- Goal: Assemble a team integration draft on part-c and track measurable outputs through design review, domain build, demo and submission.
- Files changed: shared design files 02–07, integration copies of Parts B and E, the requirements traceability matrix and `docs/BRANCH_DELIVERY_TRACKER.md`.
- How I checked it: Rendered all 13 diagrams with PlantUML, checked 59 domain method messages for class, method name and argument count, and verified six Use Cases, seven domain classes, 55 unique test rows and 11 traceability rows.
- Review pending: Team ownership, stakeholder interview evidence, and the cross-part decisions in the tracker. OpenCode Plan and the official M2–M4 checkpoints are still pending.

### 2026-12-20 - Anh (Part C) - Codex - Local preview
- Goal: Provide a runnable NiceGUI website for browser testing of UC-01 through UC-06 in a separate local preview checkout based on `dc0bb05`.
- Files changed: preview launcher, domain modules, NiceGUI page and styling, preview dependency list, and pytest suite.
- How I checked it: Ran all 62 collected pytest cases, mapped all 55 planned IDs, exercised the six Use Cases through a real browser on a temporary workspace, and verified all five mutation failure-and-restoration pairs.
- Preview-specific choices: Used `latex2mathml` for NiceGUI's LaTeX rendering and advanced the project revision after every successful project activation, including creation.
- Milestone handoff: Formal OpenCode Plan audit, team M2–M4 tags and the live stakeholder demo remain separate from this functional preview.

### 2026-12-20 - Anh (Part C) - Codex - Single-root preview
- Goal: Apply one baseline per project, render the DAG top to bottom, and offer inherited parameter names with explicit custom-key creation.
- Decisions from Anh: A project gets one root; the parameter dropdown in a child takes its options from the selected parent.
- Data migration: Split E005 and E006 into the ResNet sample project and kept E004 unchanged. Backed up the active sample before moving any node files.
- Verification: 63 pytest cases passed and cover 58 Test Case IDs. Browser checks exercised all six Use Cases plus the vertical graph, parameter dropdown, and inheritance of new custom keys. Seven isolated mutation runs failed with a guard removed and passed after restoration.
- Course handoff: The single-baseline revision is implemented and documented in the local preview for team review before integration into the submission branch.

### 2026-12-20 - Anh (Part C) - Codex - Preview publication
- Goal: Publish the tested website preview and the manual QA checklist on `part-c` for Draft PR #13.
- Files changed: Added the checklist workbook and updated the preview guide, README, and delivery tracker.
- How I checked it: Fast-forwarded the reviewed preview commits, verified the workbook copy, and reran pytest against the publication checkout.
- Milestone handoff: The published branch is a functional preview for review. The official OpenCode Plan result and course tags are separate checkpoints.

### 2026-12-20 - An (Part E) - Claude Code (Claude Opus 5.5) - Chat
- Goal: Stage 1 review of `design/parts/part_e.md` (drafted by Anh in PR #13), then Stage 3 docs `docs/UI_LAYOUT.md` and `docs/DEMO_SCRIPT.md`. No code.
- Prompt (short): "Do An's part from the team plan; read the updated AGENTS.md first."
- Files changed: design/parts/part_e.md, docs/UI_LAYOUT.md, docs/DEMO_SCRIPT.md, docs/PROGRESS.md, docs/AI_LOG.md.
- part_e.md changes: copied UC-05 and the Part E CRC rows into the file (roadmap: "move UC-05 and CRC"); added E2 `NoOpenProjectError` to UC-05, SD-05 and the methods table, with TC-E07; reworded TC-E01/E02 because `Lineage` holds flat lists, not distance levels; A7 uses a *Clear selection* button; "root" wording changed to "baseline" (one root per project).
- How I checked it: names compared with `design/04_class_diagram.puml` and TEAM_ROADMAP section 5; replayed every demo step against the preview code on branch `part-c` with a copy of the sample projects (IDs E005/E006, errors and lineage lists match the script); `pytest -q` on part-c: 63 passed.
- Problems found: `get_lineage` without an open project raises `NoOpenProjectError` but the design did not say so (now E2 / TC-E07). TC-E07 still needs a test `test_tc_e07_*` when code is built after M2.
- Design change needed: no (before M2). Shared file `design/02_use_cases.md` UC-05 is refreshed by Duy from this part file.
- Human check: An reviewed and approved the four decisions: E2 `NoOpenProjectError` + TC-E07, three-column layout with the graph in the middle, *Clear selection* button (UC-05 A7), demo presenters and the 15-minute plan.
- Earlier session (not logged before): the same tool built a JavaScript click-through prototype, demo videos and slides outside the repo, for rehearsal only. Nothing of it is in the repo.
### 2026-12-20 - Anh (Part C) - Codex - PR #13 scope correction
- Goal: Restore a design-only `main` before M2 after PR #13 brought the functional preview into `main` at `a820efe`.
- Decision: Team. Each non-empty project has one root, and only `COMPLETED` nodes can be merge parents. `project.yaml` requires `schema_version` and `name`, with extra fields accepted without validation. Executable code stays on `part-c` through the design stage.
- Scope: Retained the five part designs, shared documents and two sample projects on `main`. Restored the pre-PR source and test placeholders and removed the preview launcher, dependency file and run guide from `main`. The Part C preview remains available on `part-c`.
- Verification: The preview suite passed all 63 cases against the revised sample metadata. Both sample projects loaded without warnings with their expected roots (`E001` and `E005`). Temporary copies with extra metadata loaded as well. The staged `main` tree matched the pre-PR source, test and preview paths.

### 2026-12-20 - Phuc (Part B for Hoang)
- AI: checked `part_b.md` against file 04, found that SD-02 did not show the single-baseline check (TC-B09) and that ABANDONED parameter locking was undecided.
- Decision: Phuc. Parameters of COMPLETED and ABANDONED nodes are locked. SD-02 now checks `roots()` before creating a baseline.
- Changed: `part_b.md`, UC-02 (E4), SD-02, TC-B10 added in files 02, 06, 07.

### 2026-12-20 - Part D - Codex (GPT-6) - Design review
- Goal: Revise the Part D specification for UC-04 and UC-06.
- Files changed: design/parts/part_d.md and docs/AI_LOG.md.
- Changes: Clarified lifecycle locks, metric and search validation, filesystem errors, and read-only handling of search results. Updated TC-D14 and TC-D15.
- Verification: Reviewed the Part D signatures, diagrams, use cases and test cases together. The repo has no executable tests at this revision.
- Design change: The proposed search signature and empty-filter behavior need to be reflected in the shared class diagram and use cases.

### 2026-12-20 - Phuc - OpenCode Plan-mode audit before `m2-design-freeze`
- Tool and model: OpenCode, Plan mode (read-only), GPT-6.2 Sol Pro. Build model for later stages: Claude Sonnet 5.5 (different family).
- Task: check AGENTS.md, design/01 to 07 and docs/TRACEABILITY.md for mismatches.
- Result: all 60 explicit method calls in the sequence diagrams match file 04 (class, name, argument count). The audit also listed 15+ wording and coverage gaps.
- Fixed now (PR "Fix Plan audit mismatches"): `MultipleRootsError` added (04, SD-01b, UC-01 E7, TC-A06); `removed_links` only for a missing parent; project switch advances `project_revision` and clears the merge preview; ABANDONED parameter lock in 05 and 03; TC-E07 added and traced; AS-4 and F6 wording; UC-05 synced with Part E; TC-A04, TC-B07, TC-D06, TC-D15 made stricter.
- Not fixed, left as notes for Stage 2 (small or implementation detail): constructor arguments of `LoadReport` and error classes, lineage returning IDs only, extra test rows (unknown endpoint in `add_edge`, search edge cases, UC-04 exits), ID format in the test plan, traceability row wording.

### 2026-12-20 - Phuc - Core layout decision
- AI: compared a separate code file per part with stubs inside the shared class files.
- Decision: Phuc. Stubs inside the shared class files (keeps UML-to-code 1-to-1; each member edits only own stubs and own test file). Rules to avoid Git conflicts are in `docs/CORE_BUILD_PLAN.md`.
- Changed: `docs/CORE_BUILD_PLAN.md`, `docs/TEAM_ROADMAP.md`.

### 2026-12-20 - Phuc - Core preflight decisions
- AI (OpenCode Build session) stopped and asked two questions before writing code: who builds `next_node_id` (TC-A14), and whether the session model matched the build rules.
- Decision: Phuc. `next_node_id` is built in the core. The Build session must use Claude Sonnet 5.5. The first session ran on GPT by mistake, so it was stopped and not used.
- Changed: `AGENTS.md` (section 8), `docs/CORE_BUILD_PLAN.md`.

### 2026-12-20 - Phuc - Core build (OpenCode Build, Claude Sonnet 5.5 via OpenRouter)
- AI created `src/domain/` (errors, node, report, graph, repository, service, search, lineage) and `tests/test_part_a.py`. Parts B to E are stubs (`NotImplementedError`, comment `# Part X`).
- A first session ran on GPT by mistake and was stopped before writing code. It asked about `next_node_id` and the build model.
- Decisions: Phuc. (1) `next_node_id` is built in the core. (2) Multi-root refusal raises `MultipleRootsError` (it is in file 04). (3) A file whose `node_id` differs from its file name is skipped, reported, and its file-name id is reserved. (4) A removed missing-parent link is only removed in memory, so the report repeats it on each open. (5) `create_project` rejects a blank name or a name with `/` or `\\` (`InvalidExperimentInputError`). (6) No `project_revision` accessor is needed: the preview result carries the revision.
- Human check: Phuc and Claude compared every class and method with file 04 by script: all match. One private helper `_to_datetime` in the repository is not in 04 (private, accepted).
- Verification: `pytest -q` gives 16 passed (14 TC-A plus 2 extra tests). Mutation check: removing the `_check_no_cycle` call makes only TC-A09 fail.
- Note: PR #29 (Duy) changed wording in `design/01_problem_brief.md` after the tag `m2-design-freeze` (F3, AS-3, AS-4 explanations, no rule changed). Accepted and logged here.

### 2026-12-20 - Phuc - Stage 2 task sheet
- AI listed the stubs per part from `src/domain/` and wrote `docs/STAGE2_TASKS.md` (rules, common prompt, mutation check per part).
- Decision: Phuc. Fixtures use only Part A code, so no part waits for another. Duy runs all tests and tags `m3-domain-verified` after PRs B to E.

### 2026-12-20 - Phuc (Part B for Hoang) - OpenCode Build, Claude Sonnet 5.5 via OpenRouter
- AI implemented the `# Part B` stubs (`ExperimentGraph.copy_for_update`, `add_node`; `ExperimentNode.branch_child`, `update_parameters`; `NotebookService.record_experiment`, `branch_experiment`, `update_experiment_parameters`, `_validate_parameter_rows`) and `tests/test_part_b.py` (TC-B01 to TC-B10).
- Decision: Phuc. UC-02 E3 did not define an invalid parameter value. Parameter values must be simple (str, int, finite float, bool). Lists, dicts, None, NaN and inf are rejected with `InvalidExperimentInputError`. Reason: search and merge compare simple values, and sample projects use only simple values.
- Accepted by Phuc: the one-baseline rule is in `record_experiment` (as SD-02 shows), not in `add_node`; branching is allowed from a node in any status; editing parameters replaces the whole set.
- Human check: Phuc and Claude compared classes and methods with file 04 by script (all match; private helpers `_check_title`, `_save_and_publish` added).
- Verification: `pytest -q` gives 26 passed. Mutation check: removing the parameter lock in `update_parameters` makes TC-B03 and TC-B10 fail; restored, all pass.

### 2026-12-20 - Duy - Design check against `m2-design-freeze`
- Command: `git diff m2-design-freeze main -- design/`
- Result: one change, PR #29 (`91ed40d`), `design/01_problem_brief.md` only:
  "two or more experiments" in the problem; F3 now names LaTeX notes and the expected outcome (Class);
  AS-3 reason cites F2; AS-4 extra table cell removed.
- No rule, class, method, state or test changed. Code is not affected.
- The commit message should have been `design: clarify problem brief wording` (AGENTS.md section 4).
- Open: a broken root file turns its children into roots, so opening the project raises
  `MultipleRootsError` (checked on a copy of the sample by breaking `E001.md`). This conflicts with AS-5 and D1.
- AI: Claude compared the diff and co-draft with Duy. Duy checked it whole. 

### 2026-12-20 - An (Part E) - Claude Code, Claude Sonnet 5.5 (claude-sonnet-5-5) - Build
- Goal: implement the `# Part E` stubs (`ExperimentGraph.ancestors`, `descendants`; `NotebookService.get_lineage`) and `tests/test_part_e.py` (TC-E01 to TC-E07).
- Prompt (short): the common prompt of `docs/STAGE2_TASKS.md` for Part E (read AGENTS.md, 04, part_e.md, 06, 07; only Part E stubs; fixtures with Part A code; stop and ask if unclear; run pytest).
- A first session ran on Claude Opus 5.5, not the build model. Its code was discarded before commit and the build was redone on Sonnet 5.5.
- AI did: breadth-first walk over `parent_ids` / `child_ids`, nearest level first, each node once; `self.get` raises `NodeNotFoundError` for an unknown id; `get_lineage` uses `current_graph()` (raises `NoOpenProjectError`) and returns `Lineage`. No helper method added (the loop is written in both methods), so no public method outside 04.
- Files changed: `src/domain/graph.py` and `src/domain/service.py` (Part E stub bodies only), `tests/test_part_e.py` (new).
- How I checked it: read the diff (only Part E stub bodies changed); after `git pull origin main` (core + Part B) `pytest -q` gives 33 passed. Mutation check: (1) `get_lineage` reads `self._graph` instead of `current_graph()` -> only TC-E07 fails; (2) unknown id gives an empty list instead of `NodeNotFoundError` -> TC-E04 and TC-E03 fail. Restored, all pass.
- Open point for An/Phuc: the order inside one level follows the stored order (`parent_ids`, rebuilt `child_ids`); the tests check the order between levels only. part_e.md lists "E002, E003, then E001", which this code gives for the sample project.
- Design change needed? No.

### 2026-12-20 - Anh (Part C) - Stage 2 build (Codex, GPT-6)
- AI: Used Codex with GPT-6 for Build because Claude and Gemini were unavailable in this session. Implemented the five `# Part C` stubs and `tests/test_part_c.py`. The frozen design and other parts' methods were left as supplied by `main`.
- Decisions implemented: Only distinct `COMPLETED` parents may merge. Preview shows the sources of conflicts. Confirm checks the project revision, requires each conflict choice, and publishes the working graph after a successful save.
- Integration: Initially tested against the core with test-only stand-ins for the two pending Part B graph helpers. After pulling Part B from `main`, removed those stand-ins and ran the suite with the actual collaborators. The final service reuses the shared title validation and save/publish helpers.
- Verification: `pytest -q` on Python 3.12 returned 49 passed, including 23 Part C cases covering the 14 IDs TC-C01–TC-C14.
- Mutation checks: Disabling the `add_edge` cycle guard made TC-C09 fail with the expected missing `CycleDetectedError`. Disabling the unresolved-conflict guard made both TC-C08 cases fail with the expected missing `UnresolvedMergeConflictError`. The targeted tests and full suite passed after both guards were restored.

### 2026-12-20 - Phuc - Panel A and Stage 3 task sheet (Claude, Anthropic app)
- AI wrote `src/ui/state.py` (`UiState`, from `docs/UI_LAYOUT.md`), `src/ui/panel_a.py` (UC-01: create, open, load report) and `docs/STAGE3_TASKS.md`.
- Decision: Phuc. The skipped-files and removed-links lines stay visible after a failed open, because the old project stays open. Opening a project calls `state.select(None)` and `state.refresh()`.
- Verification: a throwaway NiceGUI user test (not kept in the repo): open a sample project, failed open keeps the old report, create a project. All passed.

### 2026-12-20 - Phuc (panel B for Hoang) - Claude (Anthropic app)
- AI wrote `src/ui/panel_b.py` (UC-02): modes Record baseline, Branch, Edit parameters; parameter rows; "Change a parent parameter" picker for branch; Markdown and LaTeX notes preview. Added `latex2mathml` to `requirements.txt` (needed by the NiceGUI LaTeX preview).
- Decision: Phuc. The panel turns typed text into bool, int or float when it looks like one (`parse_value`); the service still decides what is valid. After a successful record or branch the new node is selected.
- Verification: throwaway NiceGUI user test (not kept): record baseline; a second baseline is refused by the service; branch with an overridden parameter keeps the parent unchanged; editing a COMPLETED node shows `ParametersLockedError`. All passed. Found and fixed one panel bug (inherit picker was empty when the parent was already selected before switching to Branch).

### 2026-12-20 - Duy - Claude (chat), Claude Opus 5.5 - Build (UI join)
- Goal: `src/ui/app.py` joins the panels as in `docs/UI_LAYOUT.md`.
- Files: `src/ui/app.py` (new); `src/ui/state.py` (`report` field); `src/ui/panel_a.py` (one line `state.report = report`, agreed with Phuc).
- Panels C, D, E show a placeholder until their files are merged; app.py needs no change when they arrive.
- How I checked it: ran `python -m src.ui.app` in a browser: non-project folder -> ProjectNotFoundError; sample copy -> "4 nodes · baseline E001 · 0 skipped"; second baseline -> InvalidExperimentInputError; branch from E001 -> E005 saved, header 5 nodes. `pytest -q`: 56 passed.
- Note: AGENTS.md section 8 names Claude Sonnet 5.5; this session used Claude Opus 5.5 under the own-agent rule in docs/STAGE2_TASKS.md.

### 2026-12-20 - Trang (Part D) - Codex (GPT-6.1 Sol) - Build
- Goal: Implement the Part D lifecycle and search stubs and TC-D01 through TC-D15.
- Prompt (short): Follow docs/STAGE2_TASKS.md, edit only Part D stubs and tests, run pytest and the completion-metric mutation check, then open a small PR.
- Model decision: Claude/Gemini tooling was unavailable. The user explicitly authorized GPT Build and requested that the model be recorded here.
- Files changed: src/domain/node.py, src/domain/search.py, src/domain/service.py, tests/test_part_d.py, docs/AI_LOG.md.
- AI work: Implemented the ten Part D methods, reused the existing save-before-publish helper, and added lifecycle, validation, search, persistence, unknown-node and save-failure tests. Fixtures use the Part A graph/project APIs and node fields.
- Verification: python -m pytest -q passed (113 tests); python -m pytest tests/test_part_d.py -q passed (57 cases). TC-D01 through TC-D15 have named tests. AST comparison confirmed existing method signatures and methods outside Part D were preserved.
- Mutation check: Temporarily removed the empty-results guard in ExperimentNode.complete. TC-D04 failed with DID NOT RAISE MissingMetricError (1 failed). Restored the original guard and reran Part D (57 passed).
- Environment: Installed the existing required PyYAML dependency because the local Python environment lacked it. No dependency files changed.
- Human decisions: Lifecycle, metric validation and search behavior follow the frozen design and the user's previous Part D review instructions. Design files were not edited.

### 2026-12-20 - Anh (Part C) - Stage 3 Merge panel (Codex, GPT-6)
- AI: Used Codex with GPT-6 for the UI build because Claude and Gemini were unavailable in this session. Added `src/ui/panel_c.py` with the `build(service, state)` and redraw interface used by Panels A and B.
- Decisions implemented: Show the status of each parent candidate so the researcher can select completed experiments and rehearse the ineligible-parent error. Delegate eligibility, revision and conflict validation to `NotebookService`. Show inherited values and parent-sourced conflict choices, keep valid choices after a rejected Confirm, clear the preview on redraw, and refresh the app after saving.
- Verification: `pytest -q` passed all 113 repository cases after pulling the Part D merge. A standalone NiceGUI user simulation with Panels A and C and temporary sample copies passed preview, partial confirmation and retry, invalid parent, successful merge, changed parent selection, failed project open, project switch with identical names and IDs, and a merge with no conflicts.

### 2026-12-20 - Phuc - Final checks and tag m3 (Claude, Anthropic app)
- Tag `m3-domain-verified` created by Phuc after `pytest -q` gave 113 passed on `main`. All five parts merged; no stubs left.
- AI wrote `tools/check_uml.py` (UML-to-code check), `tools/check_ui.py` (UI has no rules) and `docs/FINAL_CHECKLIST.md`. Decision: Phuc. These are small helper scripts for the team, not part of the domain code.

### 2026-12-20 - Trang (Part D UI) - Codex (GPT-6.1 Sol) - Build
- Goal: Build the Run and Search tabs on branch panel-d following docs/STAGE3_TASKS.md and docs/UI_LAYOUT.md.
- Model: Codex GPT-6.1 Sol, using the user's authorization for their own AI agent with GPT usage recorded.
- Files changed: src/ui/panel_d.py, docs/AI_LOG.md.
- AI work: Added build(service, state) returning redraw. Run delegates Start, Record metric, Complete and Abandon to the service for the shared selected node. Search provides status, parameter bounds, metric threshold and notes keyword filters with selectable results.
- Human decision: With all filters empty, show current_graph().all_nodes() without calling search_experiments. Lifecycle rules remain delegated to the service. Errors keep form inputs and use the prescribed notifications. Successful changes refresh shared state.
- Verification: Full pytest suite passed (113 tests). Two temporary UI smoke tests outside the repo passed using real NiceGUI elements and button callbacks, covering lifecycle actions, invalid-state errors, form preservation, filtered search, empty filters, clear filters, no matches, result selection, no project and empty project. Test data used pytest tmp_path.
- Runner verification: A standalone NiceGUI page returned HTTP 200 with Run, Search and the no-project state. Browser visual inspection was not performed.
- Environment: Installed the existing required NiceGUI and latex2mathml dependencies locally. No dependency files changed.
- Integration: Updated from main after app.py was merged. Its existing Run & Search container loads panel_d without app changes. The integrated app returned HTTP 200 with panel D controls on explicit loopback port 8094. The default port 8080 was unreachable in the local environment. No browser visual inspection was performed.
- Scope: No design, domain or other panel changes.

### 2026-12-20 - An (panel E) - Claude Code, Claude Sonnet 5.5 (claude-sonnet-5-5) - Build
- Goal: `src/ui/panel_e.py` (UC-05, middle column) as in `docs/UI_LAYOUT.md` section 4.
- Prompt (short): the common prompt of `docs/STAGE3_TASKS.md` for panel E (Mermaid graph colored by status, node click and dropdown call `state.select`, ancestor and descendant lists, *Clear selection*; only `NotebookService`, node details through `service.current_graph().get(id)`).
- AI did: `build(service, state)` returns `redraw`; Mermaid `flowchart LR` with one class per node (status color, `_sel` magenta border, `_dim` opacity 0.35); titles escaped for Mermaid; every service call in `try/except` with `ui.notify`; empty states "Create or open a project" / "No experiments yet"; "<id> is the baseline" when there are no ancestors.
- Files changed: `src/ui/panel_e.py` (new).
- How I checked it: headless Edge with panel A + panel E on a copy of the sample projects. Clicked E004, E001, E002 in the graph, picked E003 in the dropdown, *Clear selection*, opened `resnet-baseline` and clicked E005: lineage lists, magenta border and dimming are correct each time. `pytest -q` passes.
- Problems found and fixed: the first version wrote `class E002 st_completed,sel`; in Mermaid the comma separates node ids, so selected and dimmed nodes lost their colors. Status badges showed the default blue. The graph was very small. Sent back to the Build session; fixed and checked again in the browser.
- Open point for An/Phuc: if `selected_id` points to a node that no longer exists, the panel shows the `NodeNotFoundError` notify and draws without highlight; it does not reset the selection itself (panel A already calls `state.select(None)` after opening a project).
- Design change needed? No.

### 2026-12-20 - Phuc - Review of panel D and app.py (Claude, Anthropic app)
- Checked Trang's panel D (PR #53) and Duy's `src/ui/app.py` with throwaway NiceGUI user tests: Run tab (invalid Complete, Start, missing metric, Record metric, Complete, invalid Abandon), the full page (open a sample project, header text) and every panel with no project open.
- Found and fixed (Phuc): (1) panel D showed a red `NoOpenProjectError` toast on every redraw when no project was open; now it shows only the empty message. (2) panel D printed "?" between node id and title; now " - ". (3) `app.py` reads `state.report` for the skipped-files count but panel A never set it, so the header never showed "skipped"; `UiState.report` added and panel A sets it.
- Verification: all tests pass; `tools/check_ui.py` and `tools/check_uml.py` print OK.

### 2026-12-20 - Trang (Part D rehearsal and reflection) - Codex (GPT-6.1 Sol) - Review
- Goal: Update main, install requirements, run the app, rehearse Trang's demo including an error case, and draft a 150-200-word reflection following Phuc's template.
- Files changed: docs/reflection/trang.md and docs/AI_LOG.md. No application bug was found during these checks.
- Setup: Pulled origin/main, ran python -m pip install -r requirements.txt successfully, and started python -m src.ui.app. Both http://localhost:8080 and http://127.0.0.1:8080 returned HTTP 200.
- Rehearsal evidence: Two temporary pytest rehearsals with real NiceGUI elements and button callbacks passed on fresh copies of image-classification inside pytest tmp_path. Created E005 by branching E002. Start followed by Complete raised MissingMetricError and retained IN_PROGRESS. Recording accuracy 0.88 then completing persisted the metric and timestamp. COMPLETED plus accuracy >= 0.86 returned E002 and E005. Clicking E005 updated shared selection. Reversed lr bounds raised InvalidSearchCriteriaError and preserved the form. Clearing filters returned five nodes without calling search_experiments.
- Limits: The computer-use skill requires node_repl, which was unavailable. Automatic approval review rejected both a remote-debug Chrome launch and ordinary Start-Process of the localhost URL with the reason "blocked by policy". Browser interaction and visual rehearsal remain pending. The actual app process was left running for the user.
- Verification: tools/check_ui.py and tools/check_uml.py passed. Full pytest result is recorded in the PR.
- Reflection: Drafted 176 words in English to match Phuc's template, crediting the AI, the user's Part D decisions, mutation evidence, team review corrections and the remaining visual check. Trang should verify the first-person draft before submitting it.

### 2026-12-20 - Anh (Part C) - Final rehearsal and reflection (Codex, GPT-6)
- Set up the integrated app from `main` on `localhost:8080` with the checked-in requirements. Opened a writable sample copy and rehearsed the setup and merge preview in Chrome.
- Checked the entire UC-03 path twice with NiceGUI user simulation on the integrated app and fresh temporary copies. A missing `epochs` selection produced `UnresolvedMergeConflictError` and preserved the `lr` selection. Retrying saved E006 as `PLANNED` with both parents and the chosen values. A planned parent was refused, and a successful project switch cleared the preview.
- Verification: 113 repository tests passed, as did `tools/check_ui.py` and `tools/check_uml.py`. Added `docs/reflection/anh.md` using the team's template and the recorded decisions and mutation evidence.

### 2026-12-20 - Anh (Part C) - Reflection evidence review (Codex, GPT-6)
- Checked PR #36 against the existing Part C log entries. Updated the reflection and report outline to match Anh's requested scope. The reflection describes the early Part B integration limitation, the switch to the shared methods, mutation results, and rehearsal evidence.
- The contribution covers Anh's decisions and Part C evidence for Duy's combined reflection. This revision changes documentation only.

### 2026-12-20 - Anh (Part C) - Reflection integration example (Codex, GPT-6)
- Added the Part C integration conflict as the reflection's concrete AI mistake. An isolated `git apply --3way` against Part B at `9603e6c` conflicted in `graph.py` imports. Codex identified the overlap, separated the imports, and the trial application then succeeded. After Part B landed on `main`, the final PR #36 used the shared implementations and passed 49 tests.
- Checked the separate sample-data evidence at `38e4d92` and in the PR #14 sample verification. The team decision about one baseline changed the earlier multi-root design. The reflection records this as an agreed data update.

### 2026-12-20 - Duy - Claude (chat), Claude Opus 5.5 - Demo run and fixes
- Goal: run `docs/DEMO_SCRIPT.md` on the real app (fresh `demo/` copy, twice), then fix what failed.
- Decision: Duy, with the team's agreement: fix every problem found; the graph drawing (bug 3) is explained in the script, not changed.
- Problems found in the first run and the fix:
  1. Panel D (Trang): after the invalid search (min > max), every later redraw showed `InvalidSearchCriteriaError` again (for example when An clicked a node). Fix: the error toast appears only when *Search* is clicked; a redraw only shows the red line.
  2. Script step 4 (An): the merge panel starts from the selected node, so after step 3 it already held E001 and the merge would get three parents. Fix: step 4 now clicks E002 first, then adds E003; the ineligible case clicks E005, then adds E002.
  3. Graph (An): Mermaid draws the E003 -> E004 link behind the E002 box. No code change; the script has the explanation (E003 has one parent, E001; the lineage list shows it).
  4. Panel D (Trang): *Record metric* showed the same text as *Start* ("E005 saved as IN_PROGRESS"), so no new message appeared. Fix: "accuracy = 0.88 recorded on E005".
  5. `src/ui/state.py` and `src/ui/panel_a.py` had the `report` line twice after two PRs added it. Removed one each.
  6. Script step 0 now gives the start command: `python -m src.ui.app`, http://localhost:8080.
  7. `demo/` added to `.gitignore`, so a rehearsal copy is never committed.
- Also added `docs/INTERVIEW.md` (interview evidence). The transcript was made with Whisper large-v3-turbo (second reading: Whisper small); Duy checks it and fills in the two `[Duy: ...]` lines.
- How we checked it: three more runs of the whole script on fresh copies, 0 problems; the invalid search followed by node clicks and a project switch shows no extra error; `pytest -q` 113 passed; `tools/check_ui.py` and `tools/check_uml.py` OK; every TC row has a test.
- Note: AGENTS.md section 8 names Claude Sonnet 5.5; this session used Claude Opus 5.5 under the own-agent rule in `docs/STAGE2_TASKS.md`. No file in `design/` or `src/domain/` was changed.

### 2026-12-21 - Duy - Claude (chat), Claude Opus 5.5 - Reflection
- Goal: Duy's paragraph `docs/reflection/duy.md` and the combined two-page `docs/REFLECTION.md`.
- Sources: `docs/REFLECTION_OUTLINE.md`; the paragraphs of Phuc, Trang, Anh and An (PR #58); `docs/AI_LOG.md`; the Git history (tags, PR numbers, times); the demo run and the mutation checks of 20/12.
- The PR #13 preview merge stays in section 5, because the Git history shows it.
- How we checked it: every PR number, commit and time against `git log`; quotes against `docs/INTERVIEW.md`; two A4 pages at 11 pt with 2 cm margins.
- To do: Duy reads `duy.md` (first person) and changes anything that does not match what he did. Hoang's paragraph is still missing.

### 2026-12-20 - An (Part E) - Decisions on the open points
- The AI (Claude Code) listed the choices it had left open in Part E and panel E; An reviewed and chose.
- Decision: An. Inside one level of `ancestors` / `descendants` the order follows `parent_ids` / rebuilt `child_ids`; tests check the order between levels only (nearest first). No code change.
- Decision: An. If panel E's `selected_id` no longer exists, the panel shows the `NodeNotFoundError` notify and draws without highlight; it does not reset the selection itself (panel A resets it after opening a project). No code change.
- An reported to Phuc the design gap found in the prototype: with one root per project, a node whose only parent file is missing becomes a second root, so the whole project is refused (conflict with UC-01 E5).

### 2026-12-21 - Duy - Claude (chat), Claude Opus 5.5 - Final checks before m4
- PR #62 was merged with all three of its files, so its change to `docs/REFLECTION.md` replaced the PR #13 row in section 5.
- Decision: Duy (21/12): PR #62 should only update the README and the tracker. This change puts the PR #13 row back and keeps Anh's new row about the `graph.py` imports.
- How we checked it: `pytest -q` 113 passed; `tools/check_ui.py` and `tools/check_uml.py` OK; 60/60 TC rows have a test; six reflection paragraphs in `docs/reflection/`; `docs/REFLECTION.md` is still two A4 pages at 11 pt.

### 2026-12-21 - Duy - Claude (chat), Claude Opus 5.5 - Anti-vibe-coding check before m4
- Ran `git diff m2-design-freeze m3-domain-verified -- design/`: one file, `01_problem_brief.md`, four lines (PR #29, `91ed40d`, merged 18:53, before the first code commit `ee9dbb2` at 19:01). No other design file changed; nothing changed in `design/` after m3.
- Section 4 of `docs/REFLECTION.md` now explains why it is a deliberate refinement and not a patch to match code. Still two A4 pages at 11 pt.

### 2026-12-22 - Trang (Part D reflection evidence) - Codex (GPT-6.1 Sol) - Review
- Goal: Revise Trang's contribution for the team's 900-1000-word report with evidence from PRs #18, #43 and #53 and explicit attribution for each AI mistake.
- Files changed: docs/reflection/trang.md, docs/AI_LOG.md.
- Evidence reviewed: design correction 5f13b02 (PR #18), domain build c37315c (PR #43), panel build e92a6b3 (PR #53), Phuc's UI correction 32a33b8, Duy's demo correction 9fdc9f2 (PR #59), the Part D test names and the existing AI log entries for design review, domain build, Phuc's panel review and Duy's demo fixes.
- Changes: Kept the individual reflection within 150-200 words. Named the draft omissions, Trang's requested corrections, Phuc's discovery and fix of the no-project notifications and broken separator, and Duy's discovery and fix of repeated search errors and ambiguous metric feedback. Each issue states the mistake, detector and correction.
- Accuracy: Described TC-D04's deliberate guard-removal failure as mutation evidence. Credited the later UI fixes to Phuc and Duy. Added no claim that Trang personally performed the browser checks documented by other members.
- Verification: Checked the referenced commits and tests in local Git history. Full pytest and diff checks are run before committing this documentation update.
