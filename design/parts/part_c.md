# Part C - Merge Experiments (Anh)

## 1. Use case

### UC-03 Merge Experiments

- **Actor:** Researcher
- **Goal:** Plan a new experiment using parameters from two or more completed experiments and preserve its lineage.
- **Preconditions:** The notebook is running.
- **Trigger:** The researcher chooses *Merge Experiments*.
- **Source:** Interview finding F4 and assumption AS-4 in the problem brief.

#### Main flow

1. The system shows the experiments in the active project. The researcher selects at least two distinct `COMPLETED` experiments as parents and supplies a title for the new experiment.
2. The system verifies that each selected parent is `COMPLETED` and compares the values supplied for each parameter key. If the parents that supply a key all give it the same value, the system inherits that value. If they supply different values, the system shows the key with the available values and their source parents.
3. The researcher chooses one of the displayed values for each conflicting key and confirms the merge.
4. The system checks that the preview is still valid for the active project. It revalidates that the selected parents belong to that project and that all are `COMPLETED`. It checks that every conflict is resolved, prepares a new `PLANNED` experiment with the merged parameters, the selected `parent_ids`, empty `results` and `executed_at` unset, and validates the new links against the graph rules.
5. The system saves the new experiment as a Markdown file. It publishes the updated graph after the save succeeds and shows the new node with its incoming links.

#### Alternative flow

- **A1 No parameter conflicts (step 2):** The system shows the inherited configuration. The researcher confirms without making conflict selections, and the flow resumes at step 4.
- **A2 Key absent from some parents (step 2):** A parent that lacks a key contributes no value for it. For example, if one parent supplies `dropout = 0.2` and the other omits `dropout`, the preview includes `dropout = 0.2` without asking the researcher to choose.
- **A3 Switch project before confirmation (between steps 2 and 4):** When UC-01 successfully switches the active project, the system immediately clears the merge preview and its unsubmitted choices. The researcher selects parents again in the active project to start a new preview.

#### Exception flows

- **E1 No active project (step 1):** The system reports `NoOpenProjectError`.
- **E2 Fewer than two distinct parents (step 2):** The system asks the researcher to select at least two different experiments.
- **E3 Parent unavailable (step 2 or 4):** An ID that is absent from the active project raises `NodeNotFoundError`.
- **E4 Conflict unresolved (step 4):** The system reports `UnresolvedMergeConflictError` with the keys that still need a valid choice. The dialog keeps the researcher's existing valid choices. After choosing the remaining values, the researcher can confirm again.
- **E5 Invalid link (step 4):** If a candidate link would create a cycle, the graph raises `CycleDetectedError`.
- **E6 Save fails (step 5):** The system reports the storage error and keeps the previous active graph.
- **E7 Ineligible parent (step 2 or 4):** If any selected parent has status `PLANNED`, `IN_PROGRESS` or `ABANDONED`, the system reports `IneligibleMergeParentError` and identifies the affected parents. The researcher can choose `COMPLETED` replacements.
- **E8 Stale preview (step 4):** If a confirmation from the previous project activation reaches the system, it reports `StaleMergePreviewError` before resolving parent IDs and asks the researcher to start a new preview.

#### Postconditions

- **Success:** The new experiment is saved and visible with one incoming link from each selected parent. The parents retain their parameters, results and status. The repository persists `parent_ids`, and reopening the project rebuilds the corresponding child links.
- **Failure:** The graph and saved experiment files remain as they were before the attempt.

#### Example

| Parameter | E002 | E003 | Merged value |
|---|---:|---:|---:|
| `model` | `cnn` | `cnn` | `cnn` |
| `batch_size` | `64` | `64` | `64` |
| `lr` | `0.001` | `0.01` | `0.001` from E002 |
| `epochs` | `20` | `50` | `50` from E003 |

The sample project records this outcome as E004 with `parent_ids: [E002, E003]` and status `PLANNED`. If the researcher confirms after choosing only `lr`, E4 asks for the `epochs` choice and retains the selected `lr` in the dialog.

**Decision: Anh.** The researcher selects a value shown from a parent for each conflict. An incomplete confirmation preserves the choices in the dialog for the next attempt.

**Decision: Anh.** Automatically inherit a key when its supplied values agree, including when only one parent supplies it.

**Decision: Anh.** Only `COMPLETED` experiments are eligible as parents for UC-03. Enforce this guard at preview and confirmation. The new experiment starts in `PLANNED`.

**Decision: Anh.** Cancel the merge preview immediately after a successful project switch. Returning to the earlier project requires a new preview.

**Decision: Anh.** Use separate exception types for an unresolved conflict, an ineligible parent, and a stale preview.

#### Related

- **Requirements:** R5 (acyclic graph), R7 (merge experiments).
- **Related use cases:** UC-01 (load and rebuild links), UC-04 (start and record results), UC-05 (explore lineage).
- **Tests:** TC-C01 to TC-C14.
- **Cross-part dependency:** Coordinate project-switch invalidation with Part A's UC-01 project activation flow.

## 2. CRC cards

### ExperimentGraph (Structurer)

**Knows:** The project's name, the nodes indexed by ID, the lineage links held by those nodes, and the IDs reserved by skipped files.

| Does | Collaborators |
|---|---|
| Build the graph from loaded nodes, rebuild child links, remove and report links to missing parents, identify roots, and reject a cycle on load (UC-01). | `ExperimentNode`, `LoadReport` |
| Provide node lookup, listing, and a working copy for updates. Allocate an ID that is absent from both the graph and the reserved IDs (UC-02, UC-03). | `ExperimentNode` |
| Resolve the selected parent IDs in this graph and require at least two distinct `COMPLETED` parents. Compare supplied parameter values, inherit keys with one agreed value and identify conflicts with their candidate values and source nodes (UC-03 steps 1–2). | `ExperimentNode` |
| Revalidate parent eligibility and conflict selections, then provide the merged parameters without changing the source nodes (UC-03 steps 3–4). | `ExperimentNode` |
| Check node IDs and links before adding a node or edge. Raise `NodeNotFoundError` for an unknown node and `CycleDetectedError` if a link would form a cycle (UC-02, UC-03). | `ExperimentNode` |
| Find ancestors and descendants, nearest first, and return each shared node once (UC-05). | `ExperimentNode` |

### NotebookService (Controller) - UC-03 responsibilities

**Knows:** The active project's graph and repository.

| Does | Collaborators |
|---|---|
| Receive the parent selection from the UI and ask the active graph for conflict details. Return those details for display (steps 1–2). | `ExperimentGraph` |
| Invalidate prior merge previews after a successful project switch and reject stale confirmations before looking up any parents (A3 and E8). | `ExperimentGraph` |
| For a valid confirmation, ask the active graph to validate the choices and prepare the merged parameters (steps 3–4). | `ExperimentGraph` |
| Coordinate preparation of the new `PLANNED` node and add it to a working copy of the graph (step 4). | `ExperimentGraph`, `ExperimentNode` |
| Ask the repository to save the node. Publish the working graph and return the saved node only after the write succeeds. Propagate errors to the UI (step 5 and exception flows). | `NodeStorageRepository`, `ExperimentGraph` |

### ExperimentNode (Information Holder) - UC-03 responsibilities

**Knows:** Its ID, title, status, timestamps, parameters, results and lineage IDs.

| Does | Collaborators |
|---|---|
| Provide its parameters when the graph compares the selected parents. The new node holds its own merged parameters, parent IDs, `PLANNED` status, empty results and unset execution timestamp (steps 2 and 4). | `ExperimentGraph`, `NotebookService` |

### NodeStorageRepository (Service Provider) - UC-03 responsibilities

**Knows:** The active project's directory and the Markdown/YAML file format.

| Does | Collaborators |
|---|---|
| Save the new node as one Markdown file using the existing safe-write procedure, recording `parent_ids` so links can be rebuilt on reopen (step 5). | `NotebookService`, `ExperimentNode` |

The merge dialog keeps the researcher's unsubmitted choices and displays the conflicts or errors returned by `NotebookService`. A successful project switch clears the dialog's preview and choices. The service checks the preview context before the graph validates the selection on confirmation.

## 3. Methods and exceptions

### Existing signatures to reuse

| Existing method | Role in UC-03 |
|---|---|
| `NotebookService.current_graph() -> ExperimentGraph` | Resolve the active graph for preview and confirmation. |
| `ExperimentGraph.get(node_id: str) -> ExperimentNode` | Resolve each selected parent within that graph. |
| `ExperimentGraph.copy_for_update() -> ExperimentGraph` | Prepare the merge on a working graph so an unsuccessful save leaves the active graph intact. |
| `ExperimentGraph.next_node_id() -> str` | Allocate the new experiment ID, taking account of the reserved IDs from Part A. |
| `ExperimentGraph.add_node(node: ExperimentNode) -> None` | Add the prepared experiment and its parent links to the working graph. |
| `ExperimentGraph.add_edge(parent_id: str, child_id: str) -> None` | Enforce the graph's link guard when adding an edge between existing nodes. |
| `NodeStorageRepository.save_node(node: ExperimentNode) -> None` | Persist the prepared experiment before the service publishes the working graph. |

### Proposed UC-03 signatures for review

| Proposed method | Responsibility |
|---|---|
| `NotebookService.preview_merge(parent_ids: list[str]) -> tuple[int, dict[str, Any], MergeConflicts]` | Return the current project revision, inherited parameters and conflicts. The dialog associates those results with the selected parent IDs. |
| `NotebookService.merge_experiments(project_revision: int, parent_ids: list[str], title: str, selections: dict[str, str]) -> ExperimentNode` | Check the preview revision before resolving IDs, validate the request, save the new node and publish the working graph. |
| `ExperimentGraph.preview_merge(parent_ids: list[str]) -> tuple[dict[str, Any], MergeConflicts]` | Validate parent eligibility and return the inherited parameters and conflict candidates. |
| `ExperimentGraph.resolve_merge_parameters(parent_ids: list[str], selections: dict[str, str]) -> dict[str, Any]` | Reuse the preview rules to validate the selected parents and return the merged parameters. |

`MergeConflicts` is shorthand for `dict[str, list[tuple[str, Any]]]`. Each key maps to its candidate pairs of parent ID and parameter value. In `selections`, each key maps to the parent supplying the chosen value. For example, `{"lr": "E002", "epochs": "E003"}` resolves both conflicts in the sample merge.

Proposed project context: `NotebookService` holds an in-memory project revision and advances it when UC-01 successfully switches the active project. Preview returns that revision. Confirm compares it with the current revision before looking up any IDs. A failed open leaves the active project and its revision intact. In an A → B → A sequence, the first A preview stays invalid.

### Exceptions

The existing exceptions `NoOpenProjectError`, `NodeNotFoundError` and `CycleDetectedError` cover E1, E3 and E5. `InvalidExperimentInputError` is proposed for E2, where the parent selection contains fewer than two distinct IDs.

| Exception type | Raised by | UI recovery |
|---|---|---|
| `UnresolvedMergeConflictError` | `ExperimentGraph` during Confirm. Provides `unresolved_keys: list[str]` for missing choices or choices outside the listed candidates. | Ask for valid values for those keys and retain the other choices. |
| `IneligibleMergeParentError` | `ExperimentGraph` during Preview or Confirm. Provides `parent_ids: list[str]` for selected parents whose status is other than `COMPLETED`. | Identify the affected parents and ask the researcher to select replacements. |
| `StaleMergePreviewError` | `NotebookService` during Confirm, before any parent lookup, when the preview revision differs from the active project revision. | Clear the stale preview and ask the researcher to start a new one. |

**Parent eligibility check (E7):** Given E002 is `COMPLETED` and E004 is `PLANNED`, a request to use both as parents is rejected with E004 identified as ineligible. No merge node is created or saved.

**Stale preview check (E8):** Given a preview from project A and a successful switch to project B that also has E002 and E003, a late confirmation of the A preview is rejected before any lookup or save in B.

## 4. Sequence diagrams

These diagrams use the proposed signatures above. SD-03a models the read-only Preview. SD-03b models Confirm, including validation on a working graph before saving.

### SD-03a - Preview merge

```plantuml
@startuml SD-03a_preview_merge
title SD-03a  UC-03 Preview Merge
actor Researcher
boundary "Merge dialog" as UI
control NotebookService as S
participant "ExperimentGraph (active)" as G

Researcher -> UI : Select parents
UI -> S : preview_merge(parent_ids)
S -> S : current_graph()
break E1 - No active project
  S --> UI : NoOpenProjectError
end

S -> G : preview_merge(parent_ids)
note over G : Resolve parent IDs and validate parent eligibility.\nCollect inherited values and conflicting candidates.
alt E2, E3 or E7 - Invalid parent selection
  G --> S : InvalidExperimentInputError, NodeNotFoundError or IneligibleMergeParentError
  S --> UI : parent selection error
  UI --> Researcher : Show what to correct
else Valid parent selection
  G --> S : inherited parameters and conflicts
  S --> UI : project revision, inherited parameters and conflicts
  UI --> Researcher : Show inherited parameters and candidate values
  opt A3 - Researcher successfully switches project through UC-01
    ref over UI, S : UC-01 Open or Switch Project
    note over S : Advance the project revision after a successful switch
    note over UI : Clear the preview and its unsubmitted choices
  end
end
@enduml
```

### SD-03b - Confirm merge

```plantuml
@startuml SD-03b_confirm_merge
title SD-03b  UC-03 Confirm Merge
actor Researcher
boundary "Merge dialog" as UI
control NotebookService as S
participant "ExperimentGraph (active)" as G
participant "ExperimentGraph (working copy)" as W
participant NodeStorageRepository as R

Researcher -> UI : Confirm title and conflict choices
UI -> S : merge_experiments(project_revision, parent_ids, title, selections)
S -> S : current_graph()
break E1 - No active project
  S --> UI : NoOpenProjectError
end
break E8 - Preview revision differs from active project revision
  S --> UI : StaleMergePreviewError
  UI --> Researcher : Start a new preview
end

S -> G : copy_for_update()
G --> S : working graph
S -> W : resolve_merge_parameters(parent_ids, selections)
W -> W : preview_merge(parent_ids)
break E2, E3 or E7 - Invalid parent selection
  W --> S : InvalidExperimentInputError, NodeNotFoundError or IneligibleMergeParentError
  S --> UI : parent selection error
  UI --> Researcher : Show what to correct
end
break E4 - A conflict lacks a valid choice
  W --> S : UnresolvedMergeConflictError(unresolved_keys)
  S --> UI : unresolved keys
  UI --> Researcher : Ask for those choices and retain other choices
end

W --> S : merged parameters
S -> W : next_node_id()
W --> S : new ID
note over S : Prepare the new ExperimentNode in PLANNED\nwith empty results, no execution timestamp and selected parent IDs
S -> W : add_node(node)
break E5 - A candidate link fails the cycle guard
  W --> S : CycleDetectedError
  S --> UI : cycle error
end

S -> R : save_node(node)
alt E6 - Save fails
  R --> S : storage error
  S --> UI : storage error
  note over S : Keep the active graph
else Save succeeds
  R --> S : saved
  note over S : Publish the working graph
  S --> UI : saved experiment
  UI --> Researcher : Show the new node and parent links
end
@enduml
```

## 5. Test Plan

Each row becomes one pytest test function named `test_tc_cxx_<short_name>`. Use parameterized cases where a row lists several inputs. Run the tests offline and use `tmp_path` for all project files. For rejection cases, compare the active graph's nodes and links and the saved files before and after the operation where applicable.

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

**Mutation checks:** Disable the conflict validation and run TC-C08. Restore it, disable cycle detection on `add_edge()` and run TC-C09. Each targeted test must fail with its guard removed and pass after restoration.

**Demo check:** In the merge dialog, confirm after choosing only `lr`. Check that the dialog asks for `epochs` and retains `lr`. Then successfully switch projects and check that the preview and unsubmitted choices are cleared. The pytest cases verify the domain exceptions and their details independently of the UI.

**Traceability:** R5 → TC-C09. R7 → TC-C01 to TC-C04, TC-C08, TC-C11, TC-C12 and TC-C14.
