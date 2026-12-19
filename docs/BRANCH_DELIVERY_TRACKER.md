# Project B - Integration Roadmap and Delivery Tracker

**Branch:** `part-c` · **Integration base:** `main` at `6fbc66e` ·
**Demo on the README:** 22 December 2026.
**Snapshot:** 20 December 2026, before the team design review.
**Review:** [Draft PR #13](https://github.com/phuctran1710/SA-experiment-notebook/pull/13).

This branch contains an integration draft for review. The team's M1 checkpoint
and the M2–M4 tags are recorded when their acceptance criteria are met. Owners
are based on the Team Roadmap. PR #12 proposes moving several integration
responsibilities from Phuc to Duy; confirm the final split at design review.

## Functional preview on part-c

The website preview now implements UC-01 through UC-06, with a single baseline
per project, a top-down DAG, and parent-based parameter options.
The browser test covered all six Use Cases and three interface checks.
All 63 collected pytest cases passed, covering 58 Test Case IDs. Seven
temporary guard mutations failed as expected and passed after restoration.
The [manual checklist](CHECKLIST_TEST_THU_CONG_EXPERIMENT_NOTEBOOK.xlsx)
contains the 58 Test Cases and three UI checks.

These results are for the functional preview in Draft PR #13. The scoreboard
below records the original design-review baseline; official milestone evidence
is collected at the relevant course checkpoint.

## Output scoreboard

| Output | Measure | Branch evidence | Status |
|---|---|---|---|
| Publish integration draft | One remote review PR | 1/1 draft PR, with the Part C and integration design commits available on `origin/part-c`. | Done |
| Part designs | 5 part files, approved by their owners | 5/5 present. B is an integration copy of its existing shared work; E derives its sequence and test rows from UC-05 and needs owner review. | Review |
| Requirements and CRC | 6 formal Use Cases and one card per domain class | 6/6 Use Cases, 7/7 CRC cards, and 11 traceability rows in `design/02_use_cases.md`, `design/03_crc_cards.md` and `docs/TRACEABILITY.md`. Stakeholder interview duration and Problem Brief sign-off still need evidence. | Review |
| UML package | 1 Use Case, 1 Class, 1 State, and Sequence coverage for 6 Use Cases | 13/13 diagrams rendered locally: 3 overview/model diagrams and 10 Sequence Diagrams. A static check verified 59 domain method calls by class, name and argument count. | Verified locally |
| Test Plan | Unique IDs and scenarios tied to the shared design | 55/55 draft rows have unique IDs: A 14, B 8, C 14, D 13, E 6. Confirm the approved count before M2. | Review |
| OpenCode Plan and M2 | Plan findings recorded and resolved; authorized tag on the approved commit | Local structural checks completed. Official OpenCode Plan runs: 0. M2 tag: absent at snapshot. | Waiting on team review and Copilot session |
| Domain and persistence | 6/6 Use Cases supported, every approved test row mapped to pytest, and reload verified | Domain modules: 0. Implemented test functions: 0/55 draft rows. Pytest collected 0 tests. | Waiting on M2 |
| Mutation checks and M3 | At least 5 assigned guards each fail a test with the guard removed; restored suite passes | 0/5 demonstrated. M3 tag: absent at snapshot. | Waiting on domain and tests |
| UI and acceptance | 5/5 panels, a runnable NiceGUI entry point, and 6/6 Demo Use Cases with exception coverage | 0/5 panels and 0/6 live Demo Use Cases verified. Demo checklist prepared below. | Waiting on M3 |
| Reflection and M4 | One team reflection of two pages, final demo evidence and authorized release tag | 0/1 reflection, 0/1 live stakeholder demo. M4 tag: absent at snapshot. | Waiting on demo and validation |

## Execution sequence

| Step | Owner | Work and output | Acceptance evidence |
|---|---|---|---|
| 1. Submit Part C and integration draft | Anh / Codex | Commit the Part C design and AI log, assemble the shared design files and publish the branch for review. | Part C and integration commits on `origin/part-c`; draft PR references this tracker. |
| 2. Review part ownership and Requirements | Duy, Phuc, Hoang, Anh, Trang, An | Confirm the integration owner. Duy finalizes the Problem Brief and interview evidence. B and E review their copied or derived files. A/D/E/C confirm the review items below. | Owner approval in the PR; 5/5 part sources and 6/6 Use Cases accepted; M1 checkpoint after integration. |
| 3. Run OpenCode Plan and freeze the design | Duy with the part owners | In read-only Plan Mode, compare the Use Cases, CRC allocations, class signatures, state guards, Sequence Diagrams, Test Plan and `AGENTS.md`. Record findings, owners, change commits and rerun outcome in `AI_LOG.md`. | The Plan transcript references an exact SHA. All UML/contract discrepancies are resolved. Duy or Phuc creates `m2-design-freeze`. |
| 4. Build the shared core | Phuc | Pick the module/stub layout. Implement the agreed graph, node model, Markdown repository, LoadReport and active-project service. Verify reserved IDs, safe writes, graph rebuild, and project activation. | Core PR merged by the team; matching Class Diagram signatures; Part A tests, one reopen round trip and cycle-on-load check pass. |
| 5. Build each domain slice in parallel | A–E owners | Use OpenCode Build Stage 1, implementing only the agreed domain and test files. On Part C implement Preview/Confirm, parent and project guards, staged save, and TC-C01–TC-C14. | Each Use Case ID maps to domain methods; approved Test Plan IDs map to pytest functions; `pytest -q` passes after integration. |
| 6. Verify guards and tag M3 | Integration owner; Duy or Phuc for the tag | Connect the slices through `NotebookService`. Remove each guard temporarily in an isolated test run, record the expected failure, restore it, and rerun the combined suite. | A: load cycle; B: completed-parameter lock; C: edge cycle and unresolved conflicts; D: required metric. Five failure/restoration pairs, no failing baseline tests, and `m3-domain-verified` on the verified SHA. |
| 7. Build and connect NiceGUI panels | An for layout/demo script; A–E for panels; integration owner for `app.py` | Use OpenCode Build Stage 2. Route panel actions through `NotebookService`. Implement the Mermaid DAG, inspector, search and user-facing domain error recovery. | 5/5 panels are reachable from a fresh launch; successful and rejected actions are shown; storage and invariants remain in the domain layer. |
| 8. Rehearse, demo, and submit | All members, with Duy coordinating | Run the checklist below on a fresh copy of the sample project. Capture failures and fixes. Each member contributes a reflection paragraph grounded in Plan findings or implementation review; Duy assembles the two-page report. | 6/6 live Use Cases, team reflection, final Git evidence and authorized `m4-final-submission` tag. |

## Review items before M2

| Item | Owner to confirm | Evidence needed |
|---|---|---|
| Problem Brief and 20-minute interview requirement | Duy | Confirm the interview record and approve `design/01_problem_brief.md`. The repo draft summarizes the interview but does not establish its duration. |
| Branch and lineage integration | Hoang, An | Review the derived B/E parts. For UC-05 confirm the read-only data contract for the inspector and how NiceGUI obtains ancestor details through `NotebookService`. Confirm TC-E01–TC-E06. |
| Project metadata | Phuc | Part A's D3 describes name and version only. The file-format example and sample include description and creation date. Confirm which keys the repository writes and which it accepts. |
| Project revision | Phuc, Anh | Confirm the hook for replacing an active project, including creating a new project while one is open. Show that a failed open retains the current project and that A → B → A rejects a Confirm from the first A session. |
| Lifecycle and search exceptions | Trang | Confirm the lifecycle signatures and decide whether the domain plan needs separate cases for invalid metrics and invalid filter criteria, which are documented Exception Flows but lack dedicated rows in the 13 D cases. |
| Layout and final ownership | Duy, Phuc | Confirm the PR #12 handoff and choose separate modules versus stubs in shared classes before Stage 1 Build. |

### Read-only Plan audit prompt

> Review this checkout's AGENTS.md, design/01 through 07, Part A–E sources,
> and docs/TRACEABILITY.md. Compare each Sequence Diagram call with the
> Class Diagram signature, every state transition and guard with its
> behavior and exception flow, and each UC/exception with its Test Plan.
> Verify persistence and UI boundaries. Report the exact file, mismatch,
> impacted Use Case or Test Case, and owner action. Prioritize the open
> review items in this tracker. Perform the review in Plan Mode without
> editing files. End with the number of unresolved discrepancies and
> whether the design is ready to freeze.

## Demo acceptance checklist

Use a copy of `sample_projects/image-classification` for any workflow that
writes a file. Record the displayed outcome and keep a replayable setup. The
sample already contains E004; a live merge must create a separate node.

| Case | Success demonstration | Rejection or edge case |
|---|---|---|
| UC-01 | Open the CNN and ResNet projects separately and verify a single baseline and reconstructed links in each. | Open an invalid folder and show that the active project survives. Demonstrate the cycle-on-load guard with a separate test fixture. |
| UC-02 | Record a baseline and branch a completed experiment with an override. | Reject direct editing of parameters on a completed node. |
| UC-03 | Merge E002 and E003 with `lr` from E002 and `epochs` from E003. Show the new `PLANNED` node and both parent links after reopen. | Confirm with `epochs` unresolved, then resolve it. Show preview invalidation after switching projects and the live-edge cycle guard from its test. |
| UC-04 | Start a planned experiment, record a metric, then complete it. | Reject completion without a metric; show the node still `IN_PROGRESS`. |
| UC-05 | Select E004 and show E001 once despite its two parent paths. | Select a root or leaf and show the appropriate empty lineage list. |
| UC-06 | Combine a status and notes filter, then apply a numeric filter. | Show the empty result state and the response to an invalid range. |

After each milestone, update the scoreboard with `status`, `actual/target`,
`owner`, `commit or PR URL`, and an evidence link or reproduced command
output. For tests, count covered Test Case IDs separately from pytest's
parameterized item count. For a blocked item, record the dependency and the
person responsible for unblocking it.
