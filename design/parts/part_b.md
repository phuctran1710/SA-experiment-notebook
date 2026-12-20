# Part B - Record and Branch (Hoang)

Integration copy of Part B's existing shared Use Case, CRC responsibilities,
Class Diagram signatures, sequence and Test Plan. For Part B owner review.

## 1. Use Case

### UC-02 Record & Branch Experiment
- **Actor:** Researcher
- **Goal:** Record a planned baseline or branch one experiment to try a parameter change.
- **Preconditions:** The app is running. Save requires an open project.
- **Trigger:** The researcher selects *Record Experiment* or *Branch Experiment*.

#### Main flow A - Record a baseline
1. Enter a title, parameter rows, and any optional author, code file, equation, expected outcome or Markdown notes. The form previews LaTeX.
2. The UI sends the fields and rows to NotebookService. The service validates them and allocates a project-local ID.
3. The service prepares a PLANNED root with empty parent IDs and results and a null execution timestamp.
4. The repository saves the node. The service publishes the updated graph and returns the node to the UI.

#### Main flow B - Branch one experiment
1. Choose the parent and a title. The dropdown contains the parent?s parameter names; selecting one shows its inherited value. Add a custom name if needed.
2. NotebookService resolves the parent in the active graph, validates the input and allocates an ID.
3. The parent creates a PLANNED child with one parent ID and an independent copy of parameters with the overrides applied. Results are empty and the execution timestamp is null.
4. The repository saves the child. The service publishes the updated graph with the new edge and returns the child.

#### Alternative flows
- **A1 Project already has a baseline:** Select a parent and use the branch flow. A direct request to create a second baseline is rejected before saving.
- **A2 No overrides:** The child inherits all parent parameter values.
- **A3 Edit parameters:** Select a node and submit replacement rows. The service saves the change if the domain permits it.

#### Exception flows
- **E1 No project:** Show an error before processing a change.
- **E2 Parent or edit target unavailable:** Show `NodeNotFoundError`.
- **E3 Invalid input:** Reject blank title, blank or duplicate trimmed parameter names or invalid values. Validate duplicates before converting rows to a dictionary.
- **E4 Completed or abandoned parameters:** Reject a direct edit of a COMPLETED or ABANDONED node with `ParametersLockedError`. The researcher can branch to try a different setup.
- **E5 Save fails:** Report the error and retain the previous active graph.

#### Postconditions
- The saved node and its lineage are available on reopen. Only parent IDs are stored. Child IDs are derived.
- Branching preserves the parent's parameter values, results and status.

#### Related
- Rules: parameters of COMPLETED and ABANDONED nodes are locked. Branch takes one parent. Merge belongs to UC-03.
- Tests: TC-B01 to TC-B10.
- Classes: `NotebookService`, `ExperimentNode`, `ExperimentGraph`, `NodeStorageRepository`.

## 2. CRC Cards

- `ExperimentNode` copies parameters for a new branch and guards direct edits after completion.
- `NotebookService` validates form input, stages changes and publishes the working graph after saving.
- `ExperimentGraph` resolves parent IDs and allocates an ID for the new node.
- `NodeStorageRepository` saves the node.

## 3. Methods and Exceptions

- `ExperimentNode.branch_child(node_id: str, title: str, overrides: dict[str, Any], author: str, code_file: str, equation: str, expected_outcome: str, notes: str) -> ExperimentNode`
- `ExperimentNode.update_parameters(parameters: dict[str, Any]) -> None` (raises `ParametersLockedError` when the node is COMPLETED or ABANDONED)
- `ExperimentGraph.copy_for_update() -> ExperimentGraph`
- `ExperimentGraph.next_node_id() -> str`
- `ExperimentGraph.add_node(node: ExperimentNode) -> None`
- `NotebookService.record_experiment(title: str, parameter_rows: list[tuple[str, Any]], author: str, code_file: str, equation: str, expected_outcome: str, notes: str) -> ExperimentNode`
- `NotebookService.branch_experiment(parent_id: str, title: str, override_rows: list[tuple[str, Any]], author: str, code_file: str, equation: str, expected_outcome: str, notes: str) -> ExperimentNode`
- `NotebookService.update_experiment_parameters(node_id: str, parameter_rows: list[tuple[str, Any]]) -> ExperimentNode`
- `NotebookService._validate_parameter_rows(rows: list[tuple[str, Any]]) -> dict[str, Any]`

Existing exceptions: `NoOpenProjectError`, `NodeNotFoundError`, `InvalidExperimentInputError`, `ParametersLockedError`.

## 4. Sequence Diagram

```plantuml
@startuml SD-02_record_or_branch
title SD-02  UC-02 Record, Branch or Edit Parameters
actor Researcher
participant "app.py (UI)" as UI
participant NotebookService as S
participant "ExperimentGraph (staged)" as G
participant ExperimentNode as N
participant NodeStorageRepository as R

Researcher -> UI : Submit experiment details or parameter rows
alt record root
  UI -> S : record_experiment(title, parameter_rows, author, code_file, equation, expected_outcome, notes)
else branch one parent
  UI -> S : branch_experiment(parent_id, title, override_rows, author, code_file, equation, expected_outcome, notes)
else edit parameters
  UI -> S : update_experiment_parameters(node_id, parameter_rows)
end
group Prepare change (abort on any error)
  S -> S : current_graph()
  S -> S : _validate_parameter_rows(rows)
  S -> G : copy_for_update()
  G --> S : detached working graph
  alt edit parameters
    S -> G : get(node_id)
    G --> S : target node
    S -> N : update_parameters(parameters)
  else record or branch
    S -> G : next_node_id()
    alt branch
      S -> G : get(parent_id)
      G --> S : parent node
      S -> N : branch_child(node_id, title, overrides, author, code_file, equation, expected_outcome, notes)
      N --> S : planned child
    else record
      S -> G : roots()
      alt the project already has a baseline
        G --> S : existing root
        note over S : Reject with InvalidExperimentInputError (single-root rule)
      else no baseline yet
        note over S : Prepare a planned root with the allocated ID
      end
    end
    S -> G : add_node(node)
  end
end
alt preparation succeeded
  S -> R : save_node(node)
  alt save succeeded
    note over S : Publish the staged graph
    S --> UI : saved node
    UI --> Researcher : show node and lineage
  else storage error
    S --> UI : error, retain previous active graph
  end
else domain error
  S --> UI : error, retain previous active graph
end
@enduml
```

## 5. Test Plan

| ID | What we test | Setup | Expected result | Fails if this rule is removed |
|---|---|---|---|---|
| TC-B01 | Record a root | Open project, valid metadata and typed parameter rows | PLANNED root with empty results, null executed_at and no parents; node saved | |
| TC-B02 | Branch a completed node | E001 completed with lr=0.01, batch_size=32 and results; override lr to 0.005 | PLANNED child with parent E001, lr=0.005, batch_size=32 and empty results; parent unchanged | parameter inheritance |
| TC-B03 | Lock completed parameters | Call parameter edit on a COMPLETED node | ParametersLockedError; in-memory parameters and file unchanged | **COMPLETED parameter guard** |
| TC-B04 | Reject missing source | Parent ID absent in active project | NodeNotFoundError; no node or edge added | active-project lookup |
| TC-B05 | Reject duplicate names | Form rows named lr and " lr " | InvalidExperimentInputError; nothing saved | duplicate-name validation |
| TC-B06 | Handle save failure | Repository raises before committing the node write | Error returned; original graph and edge lists remain intact | publish graph after save |
| TC-B07 | Keep branch parameters independent | Change a planned child after branching | Parent's parameters still have their original values | independent copy |
| TC-B08 | Restore branch after reopening | Record, branch, and reopen with notes and LaTeX source | Child and parent IDs restored, child links rebuilt, metadata and notes preserved | |
| TC-B09 | Reject a second baseline | Record the root of a project, then submit another root without a parent. | The operation raises InvalidExperimentInputError; the graph and files remain unchanged. | The single-root creation guard. |
| TC-B10 | Lock abandoned parameters | Call parameter edit on an ABANDONED node | ParametersLockedError; in-memory parameters and file unchanged | **ABANDONED parameter guard** |
