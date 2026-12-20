# Part E - Explore Lineage (An)

Owner: An. First drafted by Anh in the integration draft (PR #13), reviewed and
completed by An. This file holds the five parts of Part E: use case, CRC cards,
methods and exceptions, sequence diagram and test rows.

Shared decisions that apply here (TEAM_ROADMAP section 5): one root per project;
lineage names `ExperimentGraph.ancestors`, `ExperimentGraph.descendants`,
`NotebookService.get_lineage` and class `Lineage`.

## 1. Use Case

### UC-05 Explore Lineage
- **Actor:** Researcher
- **Goal:** Pick one experiment and see where it came from (all its ancestors, back to the
  baseline) and what was built on it (all its descendants), so the researcher can decide to keep
  going in the same direction or switch to a new one (interview F5).
- **Preconditions:** A project is open (UC-01) and it has at least one node.
- **Trigger:** The researcher clicks a node in the graph, or picks a node id from the node list.

#### Main flow
1. The researcher clicks node X in the graph.
2. The UI calls `NotebookService.get_lineage(X)`. The UI checks nothing itself.
3. The system checks that a project is open and that X is a node of that project.
4. The system collects the ancestors of X: it follows `parent_ids` up, level by level,
   until it reaches the baseline. Each ancestor is listed once, even if it can be reached by two paths.
5. The system collects the descendants of X: it follows `child_ids` down, level by level.
   Each descendant is listed once.
6. The system returns a `Lineage`: X, the ancestors (nearest first) and the descendants (nearest first).
7. The UI highlights X, its ancestors and its descendants on the graph. Other nodes are dimmed.
   Next to the graph it lists the ancestors and descendants with their status, parameters and results.
8. The researcher reads the lineage and decides what to do next: branch from X (UC-02),
   merge X with another node (UC-03), or mark X as abandoned (UC-04).

#### Alternative flows
- **A1 X is the baseline (step 4):** X has no parents. The ancestor list is empty and the UI says
  "X is the baseline". The descendants are still shown.
- **A2 X is a leaf (step 5):** X has no children. The descendant list is empty.
- **A3 X has several parents (step 4):** X was made by a merge (UC-03). All parent lines are shown.
  A shared ancestor (for example E001 in E004 -> E002 -> E001 and E004 -> E003 -> E001) is listed once.
- **A4 Switch project:** After UC-01 opens another project, lineage is asked in the newly opened
  project only. Experiments of other projects are never part of the current graph.
- **A5 ABANDONED or PLANNED nodes in the lineage (step 7):** They are shown like the others,
  with their status color. History is never hidden (AS-2).
- **A6 Pick another node:** The researcher clicks node Y. The flow starts again from step 2
  and the old highlight is replaced.
- **A7 Clear the selection:** The researcher clicks *Clear selection*. Nothing is highlighted.

#### Exception flows
- **E1 Unknown node (step 3):** X is not in the open project (for example the UI still shows an
  old id after switching projects). The system raises `NodeNotFoundError`. The UI shows the
  error and nothing is highlighted.
- **E2 No open project (step 3):** No project has been created or opened yet. The system raises
  `NoOpenProjectError`. The UI shows the error and nothing is highlighted.

#### Postconditions
- Nothing is changed: no node, link or file is written. Exploring lineage is read-only.
- The same project gives the same lineage after closing and reopening it (it depends only on `parent_ids`).

#### Related
- Rules: the graph has no loops (checked in UC-01 and UC-03), so following parents or children
  always stops; `child_ids` is rebuilt on load (UC-01), so descendants are correct after reopening.
- Tests: TC-E01 to TC-E07.
- Classes: `NotebookService.get_lineage`, `ExperimentGraph.ancestors`, `ExperimentGraph.descendants`,
  `Lineage`.
- Optional extras, only if M3 is done early (roadmap section 6): parameter diff with the parent;
  highlight the best path by a chosen metric.

**Decision: An.** Lineage is read-only and returns IDs only. The UI asks the graph for the node
details it shows, through `NotebookService.current_graph()`.
**Decision: An.** A node reached by two paths is listed once, at its nearest distance.
**Decision: An.** `NoOpenProjectError` is listed as E2, the same as the other use cases (UC-03 E1, UC-04 E1, UC-06 E1).

## 2. CRC Cards

Only the Part E responsibilities are shown. The full cards are in `design/03_crc_cards.md`.

### NotebookService (Controller) - Part E row
| Does | Collaborators |
|---|---|
| Resolve the active graph (raise `NoOpenProjectError` when there is none), ask it for a selected node's ancestors and descendants, and return a read-only `Lineage` (UC-05). | `ExperimentGraph`, `Lineage` |

### ExperimentGraph (Structurer) - Part E row
| Does | Collaborators |
|---|---|
| Look up the selected node and raise `NodeNotFoundError` for an ID absent from the graph. Traverse `parent_ids` and `child_ids` level by level to find ancestors and descendants, nearest first, with shared nodes listed once (UC-05). | `ExperimentNode` |

### Lineage (Information Holder)
**Knows:** The selected `node_id`, its ordered `ancestor_ids` and ordered `descendant_ids`.

| Does | Collaborators |
|---|---|
| Carry the selected and related IDs for presentation. Each related ID appears once, nearest first. Graph traversal is the responsibility of `ExperimentGraph` (UC-05). | `NotebookService`, `ExperimentGraph` |

## 3. Methods and Exceptions

| Class | Method or field | Returns | Raises |
|---|---|---|---|
| `NotebookService` | `get_lineage(node_id: str)` | `Lineage` | `NoOpenProjectError`, `NodeNotFoundError` |
| `ExperimentGraph` | `ancestors(node_id: str)` | `list[ExperimentNode]`, nearest first, each once | `NodeNotFoundError` |
| `ExperimentGraph` | `descendants(node_id: str)` | `list[ExperimentNode]`, nearest first, each once | `NodeNotFoundError` |
| `Lineage` | `node_id: str`, `ancestor_ids: list[str]`, `descendant_ids: list[str]` | - | - |

No new exception class is needed: Part E reuses `NoOpenProjectError` and `NodeNotFoundError`.

## 4. Sequence Diagram

```plantuml
@startuml SD-05_explore_lineage
title SD-05  UC-05 Explore Lineage
actor Researcher
boundary "NiceGUI (panel E)" as UI
control NotebookService as S
participant "ExperimentGraph (active)" as G

Researcher -> UI : Select a node
UI -> S : get_lineage(node_id)
S -> S : current_graph()
alt no project is open
  S --> UI : NoOpenProjectError
  UI --> Researcher : Show the error, highlight nothing
else a project is open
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
    UI --> Researcher : Highlight the selection and its lineage, dim the rest
  end
end
@enduml
```

## 5. Test Plan

| ID | What we test | Setup | Expected result | Fails if this rule is removed |
|---|---|---|---|---|
| TC-E01 | Inspect a merged node | E001 is a parent of E002 and E003. E002 and E003 are the parents of E004. Inspect E004. | Ancestors are E002 and E003 first, then E001. E001 appears once. E004 has no descendants. | Ancestor traversal or deduplication. |
| TC-E02 | Inspect the baseline with a shared descendant | Use the same graph and inspect E001. | The ancestors list is empty. Descendants are E002 and E003 first, then E004. E004 appears once. | Descendant traversal or deduplication. |
| TC-E03 | Isolate lineage between projects | Open the CNN project, then switch to the separate ResNet project where E005 is the baseline and E006 its child. | E005 is unavailable in CNN. In ResNet E005 has no ancestors and E006 is its only descendant; CNN nodes are unavailable. | Restricting lineage to the active project. |
| TC-E04 | Reject an unknown node | Open a project and request lineage for an ID absent from it. | `NodeNotFoundError` is raised. | Active-graph lookup. |
| TC-E05 | Keep lineage read-only and stable on reopen | Save the merged graph, snapshot node and file contents, inspect E004, then reopen and inspect E004 again. | Both requests return the same lineage. Inspecting the node leaves graph and file contents as they were. | Read-only behavior or reconstruction of links. |
| TC-E06 | Include a non-completed lineage node | E005 is `IN_PROGRESS` and E006 is its `ABANDONED` child. Inspect E005. | E006 is still returned as its descendant. | Including non-completed nodes in lineage traversal. |
| TC-E07 | Reject lineage without an open project | Start a new `NotebookService` and request lineage for E001 before creating or opening a project. | `NoOpenProjectError` is raised. Nothing is written. | Active-project check before traversal. |
