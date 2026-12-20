# Part E - Explore Lineage (An)

Integration draft derived from the team's UC-05 and the lineage names accepted
in the Team Roadmap. Sequence and test rows are for Part E owner review.

## 1. Use Case

See [UC-05 Explore Lineage](../02_use_cases.md#uc-05-explore-lineage).

## 2. CRC Cards

- `NotebookService` resolves the active graph, requests ancestry and
  descendants, and returns a read-only lineage result.
- `ExperimentGraph` traverses existing parent and child links, rejects an
  unknown ID, and reports each ancestor or descendant once, nearest first.
- `Lineage` carries the selected node ID and the ordered related node IDs.

## 3. Methods and Exceptions

- `NotebookService.get_lineage(node_id: str) -> Lineage`
- `ExperimentGraph.ancestors(node_id: str) -> list[ExperimentNode]`
- `ExperimentGraph.descendants(node_id: str) -> list[ExperimentNode]`
- `Lineage` holds `node_id: str`, `ancestor_ids: list[str]`, and
  `descendant_ids: list[str]`.
- Reuse `NodeNotFoundError` for an ID absent from the active project.

## 4. Sequence Diagram

```plantuml
@startuml SD-05_explore_lineage
title SD-05  UC-05 Explore Lineage
actor Researcher
boundary "NiceGUI (lineage)" as UI
control NotebookService as S
participant "ExperimentGraph (active)" as G

Researcher -> UI : Select a node
UI -> S : get_lineage(node_id)
S -> S : current_graph()
S -> G : ancestors(node_id)
alt selected node is unknown
  G --> S : NodeNotFoundError
  S --> UI : NodeNotFoundError
  UI --> Researcher : Show the error and clear the highlight
else selected node exists
  G --> S : ancestor nodes, nearest first and unique
  S -> G : descendants(node_id)
  G --> S : descendant nodes, nearest first and unique
  note over S : Build Lineage from the selected and related IDs
  S --> UI : Lineage
  UI --> Researcher : Highlight the selection and its lineage
end
@enduml
```

## 5. Test Plan

| ID | What we test | Setup | Expected result | Fails if this rule is removed |
|---|---|---|---|---|
| TC-E01 | Inspect a merged node | E001 is a parent of E002 and E003. E002 and E003 are the parents of E004. Inspect E004. | The first distance level contains E002 and E003. E001 is returned once at the next level. E004 has no descendants. | Ancestor traversal or deduplication. |
| TC-E02 | Inspect a root with a shared descendant | Use the same graph and inspect E001. | The ancestors list is empty. E002 and E003 are the nearest descendants and E004 appears once at the next level. | Descendant traversal or deduplication. |
| TC-E03 | Isolate lineage between projects | Open the CNN project, then switch to the separate ResNet project where E005 is the root and E006 its child. | E005 is unavailable in CNN. In ResNet E005 has no ancestors and E006 is its only descendant; CNN nodes are unavailable. | Restricting lineage to the active project. |
| TC-E04 | Reject an unknown node | Open a project and request lineage for an ID absent from it. | `NodeNotFoundError` is raised. | Active-graph lookup. |
| TC-E05 | Keep lineage read-only and stable on reopen | Save the merged graph, snapshot node and file contents, inspect E004, then reopen and inspect E004 again. | Both requests return the same lineage. Inspecting the node leaves graph and file contents as they were. | Read-only behavior or reconstruction of links. |
| TC-E06 | Include a non-completed lineage node | E005 is `IN_PROGRESS` and E006 is its `ABANDONED` child. Inspect E005. | E006 is still returned as its descendant. | Including non-completed nodes in lineage traversal. |
