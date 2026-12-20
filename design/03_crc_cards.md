# 03 - CRC Cards

Consolidated by Part C (Anh) from the designs for Parts A–E. Each
Class–Responsibility–Collaborator (CRC) card identifies what the class knows,
what it does, and which classes it works with.

| Use case | Part | Main participating classes |
|---|---|---|
| UC-01 Manage Projects | A | `NotebookService`, `NodeStorageRepository`, `ExperimentGraph`, `LoadReport`, `ExperimentNode` |
| UC-02 Record & Branch Experiment | B | `NotebookService`, `ExperimentGraph`, `ExperimentNode`, `NodeStorageRepository` |
| UC-03 Merge Experiments | C | `NotebookService`, `ExperimentGraph`, `ExperimentNode`, `NodeStorageRepository` |
| UC-04 Run & Record Results | D | `NotebookService`, `ExperimentNode`, `ExperimentGraph`, `NodeStorageRepository` |
| UC-05 Explore Lineage | E | `NotebookService`, `ExperimentGraph`, `Lineage` |
| UC-06 Search & Filter | D | `NotebookService`, `GraphSearchEngine`, `ExperimentGraph`, `ExperimentNode` |

## NotebookService (Controller)

**Knows:** The active project, its graph and repository, and the project
revision proposed for validating merge previews.

| Does | Collaborators |
|---|---|
| Provide the UI entry point. Create, open or switch the active project and return a load report. Publish a replacement project after it opens successfully (UC-01). | `NodeStorageRepository`, `ExperimentGraph`, `LoadReport` |
| Validate experiment form input, resolve the active project and target node, and coordinate recording a root, branching from one parent or updating parameters (UC-02). | `ExperimentGraph`, `ExperimentNode` |
| Ask the graph for the merge preview. Check the project revision before resolving a confirmation and have the graph validate the selected parents and conflict choices. Coordinate preparation of the new `PLANNED` node (UC-03). | `ExperimentGraph`, `ExperimentNode` |
| Invalidate merge previews after a successful project switch. Reject a stale confirmation before parent lookup (UC-01, UC-03). | `ExperimentGraph` |
| Resolve the selected node and delegate start, record metric, complete and abandon operations to it (UC-04). | `ExperimentGraph`, `ExperimentNode` |
| Stage node changes on a working graph, ask the repository to save the node, and publish the working graph after the save succeeds (UC-02, UC-03, UC-04). | `ExperimentGraph`, `ExperimentNode`, `NodeStorageRepository` |
| Ask the graph for a selected node's ancestors and descendants and return a read-only lineage result (UC-05). | `ExperimentGraph`, `Lineage` |
| Send the search filters and active graph to the search engine and return matching nodes (UC-06). | `GraphSearchEngine`, `ExperimentGraph` |
| Propagate domain and storage errors to the UI. | `ExperimentGraph`, `ExperimentNode`, `GraphSearchEngine`, `NodeStorageRepository` |

## ExperimentGraph (Structurer)

**Knows:** The project name, the nodes indexed by project-local ID, the links
recorded by those nodes, and the IDs reserved by skipped files.

| Does | Collaborators |
|---|---|
| Build the graph from loaded nodes, reconstruct `child_ids` from `parent_ids`, remove links to missing parents and report those removals. Identify the sole baseline; reject cycles or a multi-root project on load (UC-01). | `ExperimentNode`, `LoadReport` |
| Look up selected nodes and raise `NodeNotFoundError` for an ID absent from the graph (UC-02, UC-03, UC-04, UC-05). List nodes for search (UC-06). | `ExperimentNode` |
| Provide a working copy that detaches nodes and mutable values and preserves reserved IDs (UC-02, UC-03, UC-04). Allocate a new experiment ID that skips existing and reserved IDs (UC-02, UC-03). | `ExperimentNode`, `LoadReport` |
| Validate node and parent IDs before adding a node or link. Raise `CycleDetectedError` when a proposed edge would create a cycle (UC-02, UC-03). | `ExperimentNode` |
| Resolve at least two distinct `COMPLETED` parents for Preview. Compare their supplied parameter values, inherit a value when supplied values agree, and report conflicting candidates with their source parents (UC-03). | `ExperimentNode` |
| Revalidate parent eligibility and conflict selections at Confirm and produce the merged parameters while preserving the source parameters (UC-03). | `ExperimentNode` |
| Traverse `parent_ids` and `child_ids` to find ancestors and descendants, nearest first, with shared nodes listed once (UC-05). | `ExperimentNode` |

## ExperimentNode (Information Holder)

**Knows:** Its `node_id`, `title`, `status`, `created_at`, `executed_at`,
`author`, `code_file`, `equation`, `expected_outcome`, `parent_ids`,
derived `child_ids`, `parameters`, `results` and `notes`.

| Does | Collaborators |
|---|---|
| Create a `PLANNED` child with one parent ID, an independent copy of the parent's parameters with any overrides applied, empty results, and an unset execution timestamp (UC-02). | `NotebookService`, `ExperimentGraph` |
| Reject direct parameter changes after reaching `COMPLETED` or `ABANDONED` (UC-02). | `NotebookService`, `NodeStatus` |
| Provide source parameters for comparison. A new merge node holds its own merged parameters, multiple parent IDs, `PLANNED` status, empty results, and an unset execution timestamp (UC-03). | `ExperimentGraph`, `NotebookService` |
| Start a `PLANNED` experiment and record or update a valid numeric metric while `IN_PROGRESS` (UC-04). | `NotebookService`, `NodeStatus` |
| Complete an `IN_PROGRESS` experiment when results contain at least one metric. Set and lock the execution timestamp on completion (UC-04). | `NotebookService`, `NodeStatus` |
| Allow abandonment from `PLANNED` or `IN_PROGRESS`, retain recorded metrics and lock parameters. Enforce `COMPLETED` and `ABANDONED` as final states (UC-04). | `NotebookService`, `NodeStatus` |

## NodeStorageRepository (Service Provider)

**Knows:** The project directory, the project metadata format and the
Markdown/YAML serialization rules.

| Does | Collaborators |
|---|---|
| Own project-file reads and writes. Create or open the project directory and manage its `project.yaml` and `nodes/` storage (UC-01). | `NotebookService` |
| Load node files into `ExperimentNode` instances. Report skipped files and any IDs reserved by their filenames (UC-01). | `ExperimentNode`, `LoadReport` |
| Serialize each saved experiment into its own Markdown file with YAML frontmatter and a Markdown notes body. Persist `parent_ids` and leave `child_ids` to graph reconstruction. Use the fixed field order and safe-write procedure (UC-02, UC-03, UC-04). | `NotebookService`, `ExperimentNode` |

## LoadReport (Information Holder)

**Knows:** The loaded node IDs, skipped files and reasons, IDs reserved by
skipped filenames, removed parent links, and the reconstructed root IDs.

| Does | Collaborators |
|---|---|
| Collect load details from the repository and graph, expose them to the service, and report whether the load produced any issues (UC-01). | `NodeStorageRepository`, `ExperimentGraph`, `NotebookService` |

## GraphSearchEngine (Service Provider)

**Knows:** The search criteria supplied for the current request and the
matching rules for statuses, parameters, metrics and notes. It is used as a static method (it keeps no state).

| Does | Collaborators |
|---|---|
| Validate filter criteria (no active criteria, incomplete numeric filters, non-finite bounds and min above max raise `InvalidSearchCriteriaError`). Apply status, inclusive numeric parameter ranges, minimum metric thresholds and case-insensitive notes keywords (UC-06). | `NotebookService`, `ExperimentNode` |
| Combine active filters with AND and return matching nodes without modifying the graph (UC-06). | `ExperimentGraph`, `ExperimentNode` |

## Lineage (Information Holder)

**Knows:** The selected `node_id`, its ordered `ancestor_ids` and ordered
`descendant_ids`.

| Does | Collaborators |
|---|---|
| Carry the selected and related IDs for presentation. Each related ID appears once, nearest first. Graph traversal is the responsibility of `ExperimentGraph` (UC-05). | `NotebookService`, `ExperimentGraph` |

## Class Diagram integration

- `NodeStatus` is the lifecycle enum used by `ExperimentNode` and search filters.
- The shared Class Diagram draft includes Part A's `reserved_ids` decision and
  Part E's accepted `Lineage` class and operations.
- Review the draft merge, lifecycle and search contracts with their owners
  during the design audit. Part A and Part C also review project revision handling.

**Design sources:** [Shared Use Cases](02_use_cases.md),
[Part A](parts/part_a.md), [Part B](parts/part_b.md), [Part C](parts/part_c.md),
[Part D](parts/part_d.md), [Part E](parts/part_e.md), and the
[Team Roadmap](../docs/TEAM_ROADMAP.md).
