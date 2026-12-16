# 03 - CRC Cards

Part C (Anh) merges this file. Each member adds the cards for their part.

Kinds of class:
- **IH** = Information Holder (mainly keeps data)
- **SP** = Service Provider (does a job for others)
- **CT** = Controller / Coordinator (directs the work)

## Part A cards

### NotebookService (CT)
| Responsibilities | Collaborators |
|---|---|
| Be the only entry point for the UI | NodeStorageRepository |
| Create, open and switch the current project (UC-01) | ExperimentGraph |
| Keep exactly one open project and its graph | LoadReport |
| Ask the repository to save a node after every change | |
| Let domain errors pass to the UI unchanged | |

### NodeStorageRepository (SP)
| Responsibilities | Collaborators |
|---|---|
| Be the only class that reads or writes files | ExperimentNode |
| Create a project folder with `project.yaml` and `nodes/` | LoadReport |
| Save one node as `nodes/<node_id>.md` (safe write, fixed key order) | |
| Load all node files; skip broken ones and report them | |
| Turn a file into an `ExperimentNode` and back | |

### LoadReport (IH)
| Responsibilities | Collaborators |
|---|---|
| Know which nodes were loaded | NodeStorageRepository |
| Know which files were skipped, and why | ExperimentGraph |
| Know which parent links were removed | |
| Know the roots of the graph | |

### ExperimentGraph - the part Part A needs (Part C writes the full card)
| Responsibilities | Collaborators |
|---|---|
| Build itself from a list of nodes | ExperimentNode |
| Rebuild `child_ids` from `parent_ids` | LoadReport |
| Remove links to missing parents and report them | |
| Find the roots | |
| Refuse a graph with a loop (`CycleDetectedError`) | |

### ExperimentNode - the fields Part A saves (Part B writes the full card)
`node_id, title, status, created_at, executed_at, author, code_file, equation,
expected_outcome, parent_ids, parameters, results, notes`

`child_ids` is calculated, never saved.

## Part B, C, D cards - to do

## Part E cards (UC-05 Explore Lineage)

### Lineage (IH) - new, proposed to Hoang
| Responsibilities | Collaborators |
|---|---|
| Know which node was picked (`node_id`) | ExperimentGraph |
| Know its ancestors, nearest first, each once (`ancestor_ids`) | NotebookService |
| Know its descendants, nearest first, each once (`descendant_ids`) | |
| Hold ids only, never change a node | |

### ExperimentGraph - lineage part (Part C merges it into the full card)
| Responsibilities | Collaborators |
|---|---|
| Find all ancestors of a node by following `parent_ids` up to the roots (UC-05) | ExperimentNode |
| Find all descendants of a node by following `child_ids` down (UC-05) | NodeNotFoundError |
| List a shared ancestor or descendant only once (merged nodes, A3) | |
| Raise `NodeNotFoundError` for an id that is not in the graph | |

### NotebookService - lineage part
| Responsibilities | Collaborators |
|---|---|
| Give the UI the lineage of one node of the open project (UC-05) | ExperimentGraph |
| Build a `Lineage` from the graph's ancestors and descendants | Lineage |
| Change nothing and save nothing (read-only) | |
| Let `NodeNotFoundError` pass to the UI unchanged | |

Methods proposed to Hoang for `04_class_diagram.puml`:
```
ExperimentGraph.ancestors(node_id: str) -> list[ExperimentNode]
ExperimentGraph.descendants(node_id: str) -> list[ExperimentNode]
NotebookService.get_lineage(node_id: str) -> Lineage
Lineage { +node_id: str  +ancestor_ids: list[str]  +descendant_ids: list[str] }
```
## Part B cards

### ExperimentNode (IH)
| Responsibilities | Collaborators |
|---|---|
| Keep experiment identity, metadata, status, parameter values, results and lineage IDs | ExperimentGraph |
| Create a planned child with one parent ID, an independent parameter copy and overrides | NotebookService |
| Reject replacement of parameters after COMPLETED | |
| Keep branch results empty and execution timestamp null | |

### NotebookService (CT) - UC-02 responsibilities
| Responsibilities | Collaborators |
|---|---|
| Validate form input and resolve the active project and source node | ExperimentGraph |
| Stage each change on a separate working graph | ExperimentGraph, ExperimentNode |
| Delegate branching and parameter changes to the domain node | ExperimentNode |
| Save the changed node and publish the staged graph after successful persistence | NodeStorageRepository |

## Part C, D, E cards - to do
