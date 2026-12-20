# Team Roadmap - Project B

## 1. The idea
Each person owns one part from start to end: design, code, tests and one UI panel.
You work in your own files, so there are no Git conflicts and nobody waits for another person.

- Parts talk to each other only through `NotebookService` (Part A). Its methods are fixed in `design/04_class_diagram.puml`.
- Only three things are shared: the node file format (`docs/FILE_FORMAT.md`), the class names in 04, and the status rules. Do not change them alone. Ask on Line.
- The teacher checks in Git: **no code before the tag `m2-design-freeze`.**

## 2. Who owns what
| Part | Who | Design file | Code and tests | UI panel |
|---|---|---|---|---|
| A | Phuc | `design/parts/part_a.md` | `src/domain/service.py`, `repository.py`, `tests/test_part_a.py` | `src/ui/panel_a.py` (projects) |
| B | Phuc (for Hoang) | `design/parts/part_b.md` | `src/domain/experiments.py`, `tests/test_part_b.py` | `src/ui/panel_b.py` (form, branch) |
| C | Anh | `design/parts/part_c.md` | `src/domain/merge.py`, `tests/test_part_c.py` | `src/ui/panel_c.py` (merge) |
| D | Trang | `design/parts/part_d.md` | `src/domain/status.py`, `search.py`, `tests/test_part_d.py` | `src/ui/panel_d.py` (status, search) |
| E | An | `design/parts/part_e.md` | `src/domain/lineage.py`, `tests/test_part_e.py` | `src/ui/panel_e.py` (graph view) |

Phuc leads the work day to day: the plan, the progress board and the team decisions. Duy stays the nominal leader and keeps the leader's documents.
Phuc also owns Part B while Hoang is busy. Hoang only reviews `design/parts/part_b.md`.
Duy has no slice. Duy owns the problem brief, the merging and joining work (design files 02 to 07, the modules in `NotebookService`, the panels in `app.py`), the Plan-mode audit, the Git tags and the reflection.
Phuc owns the plan and the progress board (`docs/PROGRESS.md`), plus Part A and the shared core.

## 3. The order
Steps marked "in parallel" are done by everyone at the same time, each in their own file.
A stage starts only when the one before it is done.

| Stage | Git checkpoint |
|---|---|
| 1 Design | commit `M1: Problem brief, Use Cases, CRC`, then tag `m2-design-freeze` |
| 2 Code | tag `m3-domain-verified` |
| 3 UI and demo | tag `m4-final-submission` |
| Buffer: fix only, no new features | |
| Demo | |

### Stage 1 - Design
1. **In parallel.** Each owner reads their own part file in PR #13 (Anh's integration draft) and writes comments on the PR: Hoang reads `part_b.md`, An reads `part_e.md`, Trang reads `part_d.md`, Phuc reads `part_a.md`. Purpose: every owner understands and agrees with their own part.
2. **In parallel.** Duy finishes `design/01_problem_brief.md` and the interview evidence (20 minutes). Purpose: the rubric asks for it.
3. Phuc writes the shared decisions in section 5 and posts them on Line. Purpose: the design and the tests must agree on the shared rules.
4. Anh splits PR #13: only `design/`, `docs/` and `sample_projects/` go to `main`. The code (`src/`, `tests/`, preview files) stays on branch `part-c` and is NOT merged. Purpose: the teacher checks with Git that the design came before the code.
5. Duy commits `M1: Problem brief, Use Cases, CRC`. Duy or Phuc runs the Plan-mode audit with OpenCode and posts the mismatches.
6. Each owner fixes the mismatches in their own part file. Then Duy or Phuc creates the tag `m2-design-freeze`.

**Done when:** the five part files are on `main`, Plan mode finds no mismatch, and the tag is on GitHub.
**After the tag:** any change in `design/` needs its own commit `design: <reason>` and a line in `AI_LOG.md`.

### Stage 2 - Code (core first, then in parallel)
6. Phuc runs OpenCode Build for the shared core only: `ExperimentNode`, `ExperimentGraph`, repository and an empty `NotebookService`. Phuc merges it. This is the only step everyone waits for.
7. **In parallel.** Each person pulls main, runs OpenCode Build for their own module and test file only, and opens a PR. Prompt: *"Implement only <your module> and <your test file> from design/parts/part_x.md. Do not edit other files."*
8. **In parallel.** Each person runs `pytest` on their own tests and does the mutation check on their own guard: turn it off, at least one test must fail, turn it back on.
9. Duy connects the modules inside `NotebookService` and runs all tests. Failing tests go back to the owner of that part. When everything passes, Duy tags `m3-domain-verified`.

| Guard | Owner |
|---|---|
| Loop check when opening a project | Phuc |
| Parameters locked after COMPLETED | Hoang |
| `CycleDetectedError` when adding a link; unresolved conflicts | Anh |
| COMPLETED needs at least one metric | Trang |

**Done when:** all tests pass; every guard breaks a test when removed; no class outside the UML.

### Stage 3 - UI and demo (in parallel)
10. **In parallel.** Each person runs OpenCode Build for their own panel file. A panel only calls `NotebookService`. An writes `docs/UI_LAYOUT.md` first (one page) so the panels fit together.
11. Duy builds `src/ui/app.py`, which only places the five panels, and fixes joining problems.
12. Everyone rehearses the full demo with `docs/DEMO_SCRIPT.md` (An), including error cases. Each member presents their own use case and can answer: *where is the data, which class does this, what happens if it goes wrong.*
13. Each person writes one reflection paragraph (what changed in your design, what the AI did wrong, how you caught it). Duy merges them into 2 pages and tags `m4-final-submission`.

**Done when:** every use case and error case can be shown live; the UI never reads files or checks rules itself.

### Last: buffer, then demo
Fix bugs only. No new features. Drop the optional extras if anything is late.

## 4. Rules to stay independent
1. Edit only your own files from the table in section 2. Need a change in someone else's file? Send them a short message on Line.
2. Need a new method or class name? Write it in your own part file and tell Phuc. Phuc checks that it does not clash.
3. Pull main before you start. Use your own branch (`part-b`, `part-c`, ...). Send a Pull Request, check "Files changed", merge only your own PR.
4. Conflict on GitHub? "Resolve conflicts" -> "Accept both changes" -> "Mark as resolved" -> "Commit merge".
5. Log every AI use in `docs/AI_LOG.md` under your own heading.
6. After each step, post a short update on Line: done / doing / blocked.
7. Tick your line in `docs/PROGRESS.md` when a step is done. Phuc reads the board after each step.

## 5. Decisions already made
- **Skipped files keep their ID.** A broken file still reserves the ID in its file name, so a new node never overwrites it. Phuc adds `reserved_ids` to `LoadReport`.
- **Lineage names accepted:** `ExperimentGraph.ancestors`, `ExperimentGraph.descendants`, `NotebookService.get_lineage`, class `Lineage`.
- **One root per project.** Opening a project with more than one root is refused. A new baseline is rejected when the project already has one.
- **Merge parents must be COMPLETED.** Otherwise `IneligibleMergeParentError`.
- **Code stays off `main` until the tag `m2-design-freeze` exists.** Anh's preview code lives on branch `part-c` as a reference.
- **`project.yaml` requires only name and version.** Extra keys (description, created date) are accepted if present and not checked.
- **Statuses stay:** PLANNED, IN_PROGRESS, COMPLETED, ABANDONED. COMPLETED and ABANDONED are final.

## 6. Optional extras (only if Stage 2 is done early)
- Parameter diff: each node shows what changed from its parent (`lr: 0.01 -> 0.001`).
- Best path: highlight the branch with the best metric.
