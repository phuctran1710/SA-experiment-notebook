# 07 - Test Plan

Part D (Trang) merges this file. Each member adds rows for their part.
Each row becomes a pytest test named `test_tc_xx_<short_name>`.
All tests run offline and only write inside pytest's `tmp_path`.

## Part A - Projects and saving (UC-01)

| ID | What we test | Setup | Expected result | Fails if this rule is removed |
|---|---|---|---|---|
| TC-A01 | Create a project | Empty folder, name "demo" | `demo/project.yaml` and `demo/nodes/` exist; graph is empty | |
| TC-A02 | Name already used | "demo" already exists | `ProjectAlreadyExistsError`; existing files unchanged | "name already used" check |
| TC-A03 | Open a folder that is not a project | Folder without `project.yaml`, while P1 is open | `ProjectNotFoundError`; P1 is still open | |
| TC-A04 | Save and reload one node | Node with every field filled, LaTeX in notes, non-English text | Every stored field is the same after reload (`child_ids` is rebuilt, not stored) | |
| TC-A05 | Links are rebuilt | E1→E2, E1→E3, (E2, E3)→E4 saved; reopen | E1 children = [E2, E3]; E4 parents = [E2, E3] | rebuilding `child_ids` |
| TC-A06 | Reject a project with two roots | Open a project with two independent baselines while a valid project is active. | The open raises `MultipleRootsError` listing both root IDs. The valid project remains active. | The single-root load guard. |
| TC-A07 | Broken YAML file | One file with bad frontmatter | Other nodes load; the file is in `skipped_files` | |
| TC-A08 | Missing parent | E5 has parent "E99" | E5 loads as a root; link is in `removed_links` | |
| TC-A09 | Loop in files | E1 parent E2, E2 parent E1; P1 open before | `CycleDetectedError`; P1 is still open | **loop check on load** |
| TC-A10 | Switch project | Open P1, then open P2 | Current graph has only P2 nodes | |
| TC-A11 | Same node id twice | Two files both with `node_id: E1` | Second file skipped and reported | |
| TC-A12 | Safe, Git-friendly save | Save the same node twice | No `.tmp` file left; keys always in the same order | |
| TC-A13 | Unknown schema version | File with `schema_version: 99` | File skipped with a reason | |
| TC-A14 | Broken file keeps its id | Files E001, E002 are fine; `E003.md` has bad YAML | `reserved_ids` contains `E003`; the next new node id is `E004` | reserving ids of skipped files |

## Part B - Record and branch (UC-02)

| ID | What we test | Setup | Expected result | Fails if this rule is removed |
|---|---|---|---|---|
| TC-B01 | Record a root | Open project, valid metadata and typed parameter rows | PLANNED root with empty results, null executed_at and no parents; node saved | |
| TC-B02 | Branch a completed node | E001 completed with lr=0.01, batch_size=32 and results; override lr to 0.005 | PLANNED child with parent E001, lr=0.005, batch_size=32 and empty results; parent unchanged | parameter inheritance |
| TC-B03 | Lock completed parameters | Call parameter edit on a COMPLETED node | ParametersLockedError; in-memory parameters and file unchanged | **COMPLETED parameter guard** |
| TC-B04 | Reject missing source | Parent ID absent in active project | NodeNotFoundError; no node or edge added | active-project lookup |
| TC-B05 | Reject duplicate names | Form rows named lr and " lr " | InvalidExperimentInputError; nothing saved | duplicate-name validation |
| TC-B06 | Handle save failure | Repository raises before committing the node write | Error returned; original graph and edge lists remain intact | publish graph after save |
| TC-B07 | Keep branch parameters independent | Change a planned child after branching | The child has the new values. The parent's parameters still have their original values | independent copy |
| TC-B08 | Restore branch after reopening | Record, branch, and reopen with notes and LaTeX source | Child and parent IDs restored, child links rebuilt, metadata and notes preserved | |
| TC-B09 | Reject a second baseline | Record the root of a project, then submit another root without a parent. | The operation raises InvalidExperimentInputError; the graph and files remain unchanged. | The single-root creation guard. |
| TC-B10 | Lock abandoned parameters | Call parameter edit on an ABANDONED node | ParametersLockedError; in-memory parameters and file unchanged | **ABANDONED parameter guard** |

## Part C - Merge experiments (UC-03)

| ID | What we test | Setup | Expected result | Fails if this rule is removed |
|---|---|---|---|---|
| TC-C01 | Preview selected parents (Main flow, steps 1–2) | E002 and E003 are `COMPLETED` with the parameters in the UC-03 example. | Preview inherits `model=cnn` and `batch_size=64`. It reports both source values for `lr` and `epochs` with their parent IDs. The graph and files remain intact. | Conflict detection or read-only Preview. |
| TC-C02 | Confirm valid conflict selections (Main flow, steps 3–5) | Preview E002 and E003. Confirm with `{"lr": "E002", "epochs": "E003"}`. | One Markdown file is saved under a new ID. The new node is `PLANNED`, with `lr=0.001`, `epochs=50`, `model=cnn`, `batch_size=64`, both parent IDs, empty `results` and unset `executed_at`. Both parents link to the new node and retain their parameters, results and status. | Applying the selected parent values. |
| TC-C03 | Confirm without conflict selections (A1) | Two eligible parents agree on all supplied keys. Confirm with empty `selections`. | Preview reports an empty conflict map. Confirm saves one node with the inherited parameters and both parent links. | Applying the inherited values. |
| TC-C04 | Preview parameters omitted by some parents (A2) | E002 supplies `dropout=0.2` and E003 omits it. In a separate case, E002 and E003 supply different `dropout` values and a third eligible parent omits the key. | The first case inherits `0.2`. The second case reports a conflict with candidates from E002 and E003 only. | Treating an omitted key as an absent contribution. |
| TC-C05 | Request Preview without an active project (E1) | No project is open. Request Preview for two IDs. | `NoOpenProjectError` is raised. | Active-project guard. |
| TC-C06 | Request Preview with too few distinct IDs (E2) | E002 is eligible. Preview `[E002]` and `[E002, E002]` in separate cases. | `InvalidExperimentInputError` is raised in both cases. | Minimum of two distinct parents. |
| TC-C07 | Request Preview with a parent outside the active project (E3) | E002 exists in the active project. E099 exists only in a different project. Preview E002 and E099. | `NodeNotFoundError` is raised. No node, link or file is added. | Active-project parent lookup. |
| TC-C08 | Confirm an unresolved conflict (E4) | Preview E002 and E003. Confirm with `lr` selected from E002 and either omit `epochs` or give an ID outside its candidate list. | `UnresolvedMergeConflictError` reports `epochs` in `unresolved_keys`. The repository is not called. No node, link or file is added. | **Require a valid choice for every conflicting key.** |
| TC-C09 | Add an edge that would close a cycle (E5) | The graph contains `E001 → E002 → E004`. Call `add_edge("E004", "E001")`. | `CycleDetectedError` is raised. Both parents' and children's link lists match the pre-call snapshot. | **Reject cycle-producing links.** |
| TC-C10 | Confirm when persistence fails (E6) | Make `save_node()` raise a storage error before replacing the target file. Use a valid preview and complete selections. | The storage error is reported. No new Markdown file or graph link is published and the active graph matches its pre-call snapshot. | Publish the working graph only after a successful save. |
| TC-C11 | Preview and Confirm with an ineligible parent (E7) | Use one `COMPLETED` parent and parameterize the second as `PLANNED`, `IN_PROGRESS` or `ABANDONED`. Test Preview and the Confirm validation path separately. | `IneligibleMergeParentError` identifies the second parent in `parent_ids`. No node, link or file is added. | Require all parents to be `COMPLETED`. |
| TC-C12 | Confirm an old preview after a project switch (A3/E8) | Preview in project A. Switch successfully to project B, which has the same parent IDs. Parameterize Confirm in B and Confirm after switching back to A. Use the original preview revision. | `StaleMergePreviewError` is raised before parent lookup or repository save. No graph or file is changed by the rejected Confirm. | Compare the preview revision before resolving selected parents. |
| TC-C13 | Confirm after a failed attempt to open another project (UC-01/UC-03 integration) | Preview in A. Try to open a folder without `project.yaml`. Confirm using the original revision and valid choices. | UC-01 reports `ProjectNotFoundError` and A stays active. The existing preview can still be confirmed and the new node is saved in A. | Advance the project revision only after a successful project switch. |
| TC-C14 | Reopen a project after a merge (Success postcondition) | Confirm a merge with at least two eligible parents in a temporary project. Reopen it. | The merged node reloads with the same status and parameters and all parent IDs. Each parent's `child_ids` includes the merged node, and the saved Markdown records `parent_ids` without persisting `child_ids`. | Preserve multi-parent lineage across persistence. |

## Part D - Run, record results, and search (UC-04/UC-06)

| ID | What we test | Setup | Expected result | Fails if this rule is removed |
|---|---|---|---|---|
| TC-D01 | Start a planned experiment | Start a PLANNED node | Status becomes IN_PROGRESS | |
| TC-D02 | Record a metric | Record `accuracy = 0.95` on an IN_PROGRESS node | `results` contains `accuracy: 0.95`; status stays IN_PROGRESS | |
| TC-D03 | Complete with a metric | Complete an IN_PROGRESS node with `accuracy = 0.95` and unset `executed_at` | Status becomes COMPLETED and `executed_at` is set and locked | |
| TC-D04 | Reject completion without a metric | Complete an IN_PROGRESS node with empty `results` | `MissingMetricError`; status, results and `executed_at` stay unchanged | Completion requires at least one metric |
| TC-D05 | Abandon a running experiment | Abandon an IN_PROGRESS node with a saved metric | Status becomes ABANDONED; the saved metric is retained | |
| TC-D06 | Reject changes to final states | Attempt to start a COMPLETED node and an ABANDONED node, then change a parameter of each | The restarts raise `InvalidStateTransitionError`; the parameter changes raise `ParametersLockedError`; nodes stay unchanged | Final states cannot be restarted |
| TC-D07 | Filter by status | E001 is COMPLETED and E002 is PLANNED; filter by COMPLETED | Only E001 matches | Status filter |
| TC-D08 | Filter by parameter range | E001 has `learning_rate = 0.01`, E002 has `0.1`; search from `0.001` to `0.01` | Only E001 matches, including the upper boundary | Parameter range filter |
| TC-D09 | Filter by metric threshold | E001 has `accuracy = 0.95`, E002 has no accuracy; search for `accuracy >= 0.95` | Only E001 matches | Metric threshold filter |
| TC-D10 | Filter by notes keyword | E001 notes contain `CNN model`; E002 notes contain `Baseline`; search for `cnn` | Only E001 matches | Case-insensitive notes search |
| TC-D11 | Combine filters | E001 is COMPLETED with CNN in notes, E002 is COMPLETED without CNN, E003 is IN_PROGRESS with CNN | Filtering by COMPLETED and CNN returns only E001 | All active filters must match |
| TC-D12 | Abandon a planned experiment | Abandon a PLANNED node with empty results and unset `executed_at` | Status becomes ABANDONED; results stay empty and `executed_at` stays unset | |
| TC-D13 | Replace an existing metric | Record accuracy again on the same IN_PROGRESS node | The new metric replaces the previous value; status is unchanged | |
| TC-D14 | Reject invalid metric data | On an IN_PROGRESS node, try an empty metric name and try values `"0.95"`, `NaN`, `inf` and `-inf` with a valid name | Each attempt raises `InvalidMetricError` and leaves the metrics unchanged | Metric input validation |
| TC-D15 | Reject invalid search criteria | Search with no criteria, a blank keyword alone, a numeric filter with a name but neither bound, or `parameter_min` above `parameter_max` | Each search raises `InvalidSearchCriteriaError` and leaves the graph unchanged | Search criteria validation |

## Part E - Explore lineage (UC-05; draft for owner review)

| ID | What we test | Setup | Expected result | Fails if this rule is removed |
|---|---|---|---|---|
| TC-E01 | Inspect a merged node | E001 is a parent of E002 and E003. E002 and E003 are the parents of E004. Inspect E004. | The first distance level contains E002 and E003. E001 is returned once at the next level. E004 has no descendants. | Ancestor traversal or deduplication. |
| TC-E02 | Inspect a root with a shared descendant | Use the same graph and inspect E001. | The ancestors list is empty. E002 and E003 are the nearest descendants and E004 appears once at the next level. | Descendant traversal or deduplication. |
| TC-E03 | Isolate lineage between projects | Open the CNN project, then switch to the separate ResNet project where E005 is the root and E006 its child. | E005 is unavailable in CNN. In ResNet E005 has no ancestors and E006 is its only descendant; CNN nodes are unavailable. | Restricting lineage to the active project. |
| TC-E04 | Reject an unknown node | Open a project and request lineage for an ID absent from it. | `NodeNotFoundError` is raised. | Active-graph lookup. |
| TC-E05 | Keep lineage read-only and stable on reopen | Save the merged graph, snapshot node and file contents, inspect E004, then reopen and inspect E004 again. | Both requests return the same lineage. Inspecting the node leaves graph and file contents as they were. | Read-only behavior or reconstruction of links. |
| TC-E06 | Include a non-completed lineage node | E005 is `IN_PROGRESS` and E006 is its `ABANDONED` child. Inspect E005. | E006 is still returned as its descendant. | Including non-completed nodes in lineage traversal. |
| TC-E07 | Reject lineage without an open project | Start a new `NotebookService` and request lineage for E001 before creating or opening a project. | `NoOpenProjectError` is raised. Nothing is written. | Active-project check before traversal. |
