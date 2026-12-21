# Demo Script

Owner: An (Part E). Everyone rehearses with this script, including the error cases.
Each member presents their own use case and must be able to answer the three questions:
**where is the data, which class does this, what happens if it goes wrong** (section 4).

Target length: about 15 minutes, then questions. Cut the "if time" lines first if the teacher's limit is shorter.
The screen layout is in `docs/UI_LAYOUT.md`.

## 0. Before the demo (Duy, 5 minutes before)

1. Fresh copy of the sample data, so every run starts the same:
   copy `sample_projects/image-classification` and `sample_projects/resnet-baseline` into an empty folder `demo/`
   in the repo root (`demo/` is in `.gitignore`, so it is never committed).
2. Start the app from the repo root: `python -m src.ui.app`, then open http://localhost:8080 in the browser.
3. Second window: a terminal in the repo, ready for `pytest -q`.
4. Backup if the app fails: the demo videos and slides (one video per use case and test case).

The node IDs below assume this exact order. If a step fails, say so, then continue with the next one.

## 1. Script

| # | Time | Who | Do (click by click) | Point out |
|---|---|---|---|---|
| 1 | 1:00 | Duy | Slide: the problem and the stakeholder interview (F1-F5). One sentence per member's part. | Experiments form a DAG: one baseline, branches, merges. |
| 2 | 2:00 | Phuc | **UC-01.** *Open project* `demo/image-classification`. | Graph E001-E004; load report "4 loaded, baseline E001, 0 skipped". |
|   |      |      | *Open project* on `demo/` (no `project.yaml`). | `ProjectNotFoundError`; the old project stays open. |
|   |      |      | Terminal: `pytest -q -k "tc_a09 or tc_a06"`. | Loop in files and two roots are refused on load (guard: loop check). |
| 3 | 2:00 | Hoang (Phuc backup) | **UC-02.** Select E002, tab *Experiment*, *Branch*: title "Smaller batch", `batch_size = 32`, save. | New **E005** PLANNED under E002; other values inherited. |
|   |      |      | Select E001 (COMPLETED), change `lr` to 0.5, save. | `ParametersLockedError`: branch instead (guard: parameter lock). |
|   |      |      | *Record experiment* (a second baseline). | `InvalidExperimentInputError`: one baseline per project (TC-B09). |
| 4 | 2:30 | Anh | **UC-03.** Click **E002** in the graph. Tab *Merge*: E002 is already in *Parent experiments* (the merge panel starts from the selected node). Add E003, title "Stable lr and long training", *Preview*. | Inherited `model`, `batch_size`; conflicts `lr`, `epochs`. Do not click the graph before *Confirm*: a click sets the parents back to the clicked node. |
|   |      |      | Choose only `lr = 0.001` (E002), *Confirm*. | `UnresolvedMergeConflictError`; the `lr` choice is kept. |
|   |      |      | Choose `epochs = 50` (E003), *Confirm*. | New **E006** PLANNED with two parents. |
|   |      |      | Click **E005** in the graph (PLANNED, now filled in as parent), add E002, *Preview*. | `IneligibleMergeParentError`: only COMPLETED parents. |
| 5 | 2:00 | Trang | **UC-04.** Select E005, tab *Run*: *Start*, then *Complete*. | `MissingMetricError`; E005 stays IN_PROGRESS (guard: metric required). |
|   |      |      | *Record metric* `accuracy = 0.88`, *Complete*. | E005 COMPLETED and green; parameters now locked. |
|   |      |      | **UC-06.** Tab *Search*: status COMPLETED, metric `accuracy` >= 0.86. | E002 and E005 only. Click E005 in the list: the graph selects it. |
|   |      |      | Parameter `lr` from 0.1 to 0.01 (min > max), *Search*. Then *Clear filters*. | `InvalidSearchCriteriaError`. *Clear filters* shows all experiments again. |
| 6 | 2:00 | An | **UC-05.** Click **E006** in the graph. | Ancestors E002, E003, then E001 **once**, although there are two paths. |
|   |      |      | Click **E001**. | "E001 is the baseline". Descendants E002, E003, then E004, E005, E006. |
|   |      |      | Click **E004**. | Leaf: no descendants. *Clear selection* removes the highlight. |
|   |      |      | *Open project* `demo/resnet-baseline`, click E005. | Other project, own baseline; E006 ABANDONED is still shown (history is never hidden). |
|   |      |      | Terminal: `pytest -q -k tc_e`. | Unknown node and no open project are rejected (TC-E04, TC-E07). |
| 7 | 1:30 | Duy | Terminal: `pytest -q`; slide: guards and mutation checks; `docs/AI_LOG.md`. | All tests pass; each guard has a test that fails when the guard is removed. |
| 8 | if time | Anyone | Open `demo/image-classification/nodes/E006.md` in an editor. | YAML frontmatter, `parent_ids: [E002, E003]`, notes in Markdown. |

**If someone asks about the line between E002 and E003 in the graph:** Mermaid draws the link
E003 -> E004 behind the E002 box, so it can look as if E002 and E003 are connected. They are not:
E003 has one parent, E001 (`parent_ids: [E001]` in `E003.md`). Click E003: its ancestors list shows E001 only.
The arrows and the lineage list come from `parent_ids`; the drawing only places the boxes.

## 2. Reset between rehearsals

Close the app, delete `demo/`, copy the two sample projects again, start the app. Never demo on
`sample_projects/` itself: the tests and the next rehearsal need it unchanged.

## 3. Who checks what before the demo day

| Check | Who |
|---|---|
| Every step above works on a fresh `demo/` copy, twice in a row | An (with each presenter) |
| `pytest -q` is green on the tagged commit | Duy |
| Each presenter has said their answers to section 4 out loud once | each member |

## 4. The three questions, per use case

| Use case | Where is the data? | Which class does this? | What happens if it goes wrong? |
|---|---|---|---|
| UC-01 | `project.yaml` + one `nodes/<id>.md` per experiment | `NotebookService` -> `NodeStorageRepository` -> `ExperimentGraph` (`LoadReport`) | Broken file skipped and listed; loop or two roots: refused, old project stays open |
| UC-02 | New file `nodes/<id>.md`; only `parent_ids` is stored | `NotebookService` -> `ExperimentNode.branch_child` -> repository | Bad input or locked parameters: error, nothing saved |
| UC-03 | New node file with several `parent_ids` | `NotebookService` -> `ExperimentGraph.preview_merge` / `resolve_merge_parameters` | Unresolved conflict, ineligible parent, stale preview or cycle: error, nothing saved |
| UC-04 | `status`, `results`, `executed_at` in the node file | `NotebookService` -> `ExperimentNode.start` / `record_metric` / `complete` | Complete without metric or wrong state: error, node unchanged |
| UC-05 | Nothing is written; read from `parent_ids` (`child_ids` rebuilt on load) | `NotebookService.get_lineage` -> `ExperimentGraph.ancestors` / `descendants` -> `Lineage` | Unknown node or no project: error, nothing highlighted |
| UC-06 | Nothing is written; reads the open graph | `NotebookService.search_experiments` -> `GraphSearchEngine.search` | Invalid range or criteria: `InvalidSearchCriteriaError` |
