# Team Roadmap - finish by Sunday 20/12, demo on 22/12

## Five simple rules
1. **Design first, code later.** The teacher checks Git: the tag `m2-design-freeze` must exist before any code.
2. **Same names everywhere.** Use only the names in `design/04_class_diagram.puml`.
3. **One branch per person** (`part-a` ... `part-e`). Send your work as a Pull Request.
   Check the "Files changed" tab before you merge, and only merge your own PR.
   **Only Duy or Phuc create tags.**
4. **Log every AI use** in `docs/AI_LOG.md`.
5. **Read first:** `AGENTS.md`, the Assumptions in `design/01_problem_brief.md`, and `docs/DATA_FLOW.md`.

## Schedule
| Day | Milestone | Who | What |
|---|---|---|---|
| Sun 13/12 | Skeleton | Phuc (A) | Repo, AGENTS.md, UC-01, Part A CRC/UML/tests, docs (done) |
| Mon 14/12 | **M1** (commit) | Everyone | Write your use case and CRC cards (see table below). Evening: Duy merges and commits "M1: Problem brief, Use Cases, CRC" |
| Tue 15/12 | UML | Everyone | Hoang: class diagram. Trang: state diagram and test plan. An: sequence diagrams. Everyone sends their UML parts and test cases to these owners |
| Wed 16/12 | **M2** (tag) | Duy + team | Duy runs OpenCode **Plan mode** to check that all design files agree. Fix the gaps. Evening: tag `m2-design-freeze` |
| Thu 17/12 | Build domain | Phuc runs OpenCode; everyone reviews their part | Generate `src/domain/` and `tests/`, run pytest |
| Fri 18/12 | **M3** (tag) | Team | Fix tests. Mutation check: turn off each guard, a test must fail. Duy tags `m3-domain-verified` |
| Sat 19/12 | UI | Phuc runs OpenCode Build (stage 2); An owns the app layout; everyone checks their own panel | NiceGUI calls only `NotebookService` |
| Sun 20/12 | **M4** (tag) | Team | Rehearse the demo (An's script), write the 2-page reflection, Duy tags `m4-final-submission` |
| Mon 21/12 | Buffer | | Fix surprises |
| Tue 22/12 | **Demo** | | |

## What each person does before M2
| Part | Who | Use case (file 02) | CRC (file 03) | UML | Tests (file 07) |
|---|---|---|---|---|---|
| A | Phuc | UC-01 (done) | done | Part A (done) | TC-A01 to A13 (done) |
| B | Hoang | UC-02 Record & Branch (form fields: title, author, code_file, equation, expected_outcome, parameters, notes with LaTeX) | ExperimentNode | **owns 04_class_diagram** and the shared names list (start from the Part A names already in 04) | TC-B.. (parameters locked after COMPLETED, `branch_child`) |
| C | Anh | UC-03 Merge | ExperimentGraph; **merges file 03** | adds merge methods to 04 | TC-C.. (`CycleDetectedError`, parameter conflicts, `NodeNotFoundError`) |
| D | Trang | UC-04 Run & Results, UC-06 Search | GraphSearchEngine | **owns 05_state_diagram** | **owns 07_test_plan**, TC-D.. |
| E | An | UC-05 Explore Lineage | lineage methods (`ancestors`) | **owns 06_sequence_diagrams**; owns demo script and sample data (`sample_projects/` is a starting point) | TC-E.. (ancestors with several parents) |
| Lead | Duy | merges file 02, finishes file 01 | | runs Plan mode | tags, reflection |

Use the Part A sections as the example to follow.

## Our extras (to stand out)
- **AI log, traceability matrix, data-flow diagram:** in `docs/` (done).
- **Optional, only if time allows after M3:** parameter diff (each node shows what changed from its parent, e.g. `lr: 0.01 -> 0.001`) and best path (highlight the branch with the best metric). Not required, so they do not add load before the deadline.

## AI tool
OpenCode with the GitHub Copilot provider (free with the GitHub Student Pack).
Build with Claude Sonnet; run the Plan check with a different model (GPT or Gemini).
