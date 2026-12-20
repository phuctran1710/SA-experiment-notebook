# Part A - Projects, Saving and Loading (Phuc)

Owner: Phuc. After the tag `m2-design-freeze` this file is the source for the Part A sections in files 02 to 07.
It replaces the Part A text there. The only new rule is `reserved_ids` (decision D2 below).

## My decisions
| ID | Decision | Options considered | Choice | Why |
|---|---|---|---|---|
| D1 | Broken node file when opening a project | Skip and report / stop opening / and 4 more | Skip and report (AS-6). The report is shown when the project opens and the skipped-files list stays on screen. | Decision: Phuc. One broken file should not block the whole project, but the researcher must always see which file is broken. |
| D2 | Does a skipped file keep its node id? | Keep from the file name / forget / `_broken/` folder / UUID / counter / block new nodes | Keep, as `reserved_ids` | Decision: Phuc. A new node must never overwrite a file the researcher can still repair. |
| D3 | What `project.yaml` stores | Name and version only / plus node list / plus `next_id` / and 3 more | Name and version only (AS-7) | Decision: Phuc. The data lives in one place only, so hand edits or deleted files cannot make a list wrong. |
| D4 | When a node is saved | After every change / Save button / timer / on close / `.bak` copy / draft | After every change (AS-10) | Decision: Phuc. The researcher never has to remember to save and loses nothing if the computer stops suddenly. |

## 1. Use case
## UC-01 Manage Projects
- **Actor:** Researcher
- **Goal:** Create a project, open a project, or switch to another project.
  A project is one experiment graph stored in one folder.
- **Preconditions:** The app is running.
- **Trigger:** The researcher clicks *New Project* or *Open Project*.

### Main flow A - Create a project
1. The researcher types a project name and picks a folder.
2. The system checks that no folder with that name exists there.
3. The system creates `<folder>/<name>/project.yaml` and an empty `nodes/` folder.
4. The new, empty project replaces the project that was open.
5. The system shows the project name and an empty graph.

### Main flow B - Open a project
1. The researcher picks a project folder.
2. The system checks that the folder has a `project.yaml` file.
3. The system reads every file in `nodes/` (YAML frontmatter + notes).
4. The system rebuilds the graph: it connects each node to its `parent_ids`,
   rebuilds `child_ids`, and finds the roots (nodes with no parent).
5. The system checks that the graph has no loop and that a non-empty project has exactly one root.
6. The loaded project replaces the project that was open.
7. The system shows the graph and a load report (number of nodes, roots, skipped files).
   If files were skipped, the list of skipped files (file name and reason) stays visible on the screen until another project is opened.

### Alternative flows
- **A1 Switch project:** A project is already open and the researcher opens another one.
  Main flow B runs. Nothing is lost, because every change was already saved (AS-10).
- **A3 Empty project:** There are no node files. An empty graph is shown. This is not an error.

### Exception flows
- **E1 Name already used (A2):** The system shows `ProjectAlreadyExistsError`. Nothing is written.
- **E2 Not a project folder (B2):** The system shows `ProjectNotFoundError`. The old project stays open.
- **E3 Broken node file (B3):** Bad YAML, a missing required field, a wrong type, or an unknown
  `schema_version`. The file is skipped and listed in the load report. Other nodes still load.
  The file name still reserves its node id (for example `E003.md` reserves `E003`), so a new node never gets that id.
  The researcher sees a message such as "E003.md was skipped: missing title" and can look at the list again at any time.
- **E4 Same node id twice (B3):** The second file is skipped and reported. Its file name id is reserved too.
- **E5 Missing parent (B4):** A `parent_id` points to a node that does not exist.
  That link is removed and reported. The node still loads.
- **E6 Loop in files (B5):** Hand-edited files make a loop. The system shows `CycleDetectedError`.
  Nothing is replaced. The old project stays open.
- **E7 More than one root (B5):** Reject the project and report the root IDs. The previous project stays open.

### Postconditions
- Exactly one project is open, and the graph in memory matches the files on disk.
- Closing and reopening a project gives the same nodes, parameters, results, notes and links.

### Related
- Rules: no loops; `child_ids` rebuilt on load.
- Tests: TC-A01 to TC-A14.
- Classes: `NotebookService`, `NodeStorageRepository`, `ExperimentGraph`, `LoadReport`.

## 2. CRC cards
### Part A cards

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
| Know which node ids are reserved by skipped files (taken from the file name) | |
| Know which parent links were removed | |
| Know the roots of the graph | |

### ExperimentGraph - the part Part A needs (Part C writes the full card)
| Responsibilities | Collaborators |
|---|---|
| Build itself from a list of nodes | ExperimentNode |
| Rebuild `child_ids` from `parent_ids` | LoadReport |
| Remove links to missing parents and report them | |
| Find the roots | |
| Keep the reserved ids from the report, so `next_node_id` never reuses them | |
| Refuse a graph with a loop (`CycleDetectedError`) | |

### ExperimentNode - the fields Part A saves (Part B writes the full card)
`node_id, title, status, created_at, executed_at, author, code_file, equation,
expected_outcome, parent_ids, parameters, results, notes`

`child_ids` is calculated, never saved.

## 3. Methods, fields and exceptions
These names are already in `design/04_class_diagram.puml`. One field is new:

```text
LoadReport
  +reserved_ids: list[str]      <- NEW: node ids taken from the names of skipped files
```

- `ExperimentGraph.from_nodes(project_name, nodes, report)` copies `report.reserved_ids` into the graph.
- `copy_for_update()` keeps the reserved ids.
- **Needs Hoang (Part B):** `ExperimentGraph.next_node_id()` must skip every id in the loaded nodes and in `reserved_ids`.
  This answers the note in file 04 ("confirm with Part A how skipped files reserve IDs").
- Exceptions used by Part A: `ProjectAlreadyExistsError`, `ProjectNotFoundError`, `InvalidNodeFileError` (raised inside, caught, reported), `CycleDetectedError`.

## 4. Sequence diagrams
```plantuml
@startuml SD-01a_create_project
' Owner: Part E (An) merges this file. Part A sequences below.
title SD-01a  UC-01 Create Project
actor Researcher
participant "app.py (UI)" as UI
participant NotebookService as S
participant NodeStorageRepository as R
participant LoadReport as LR
participant ExperimentGraph as G
database "project folder" as FS

Researcher -> UI : New Project (name, folder)
UI -> S : create_project(parent_dir, name)
S -> R : create_project(parent_dir, name)
alt folder already exists
  R --> S : ProjectAlreadyExistsError
  S --> UI : ProjectAlreadyExistsError
  UI --> Researcher : show error (nothing changed)
else ok
  R -> FS : create name/, nodes/, project.yaml
  R --> S : repository
  S -> LR ** : new LoadReport()
  S -> G : from_nodes(name, [], report)
  G --> S : empty graph
  S -> S : replace current repository and graph
  S --> UI : report
  UI --> Researcher : show project name and empty graph
end
@enduml

@startuml SD-01b_open_project
title SD-01b  UC-01 Open or Switch Project
actor Researcher
participant "app.py (UI)" as UI
participant NotebookService as S
participant NodeStorageRepository as R
participant LoadReport as LR
participant ExperimentGraph as G
database "project folder" as FS

Researcher -> UI : Open Project (folder)
UI -> S : open_project(project_dir)
S -> R : open_project(project_dir)
alt no project.yaml
  R --> S : ProjectNotFoundError
  S --> UI : ProjectNotFoundError
  UI --> Researcher : show error (old project stays open)
else ok
  R --> S : repository
  S -> LR ** : new LoadReport()
  S -> R : load_all(report)
  loop each file in nodes/
    R -> FS : read file
    R -> R : _parse_file(path)
    alt broken file, unknown schema_version, or duplicate id
      R -> LR : add to skipped_files (file, reason)
      R -> LR : add file name id to reserved_ids
    else ok
      R -> LR : add to loaded (node_id)
    end
  end
  R --> S : nodes
  S -> G : from_nodes(name, nodes, report)
  G -> G : connect parent_ids, rebuild child_ids
  G -> LR : add to removed_links (child, missing parent)
  G -> G : _check_no_cycle()
  alt loop found
    G --> S : CycleDetectedError
    S --> UI : CycleDetectedError
    UI --> Researcher : show error (old project stays open)
  else no loop
    G -> LR : set roots
    G --> S : graph
    S -> S : replace current repository and graph
    S --> UI : report
    UI --> Researcher : draw Mermaid graph, show load report and keep the skipped-files list visible
  end
end
@enduml

@startuml SD-01c_save_node
title SD-01c  Save a node (used by every use case that changes a node)
participant NotebookService as S
participant NodeStorageRepository as R
database "nodes/<id>.md" as F

S -> R : save_node(node)
R -> R : _render_file(node)
note right : fixed key order,\nschema_version: 1
R -> F : write <id>.md.tmp
R -> F : os.replace(<id>.md.tmp, <id>.md)
note right : safe write: the old file is\nreplaced in one step
@enduml
```

## 5. Test rows
## Part A - Projects and saving (UC-01)
| ID | What we test | Setup | Expected result | Fails if this rule is removed |
|---|---|---|---|---|
| TC-A01 | Create a project | Empty folder, name "demo" | `demo/project.yaml` and `demo/nodes/` exist; graph is empty | |
| TC-A02 | Name already used | "demo" already exists | `ProjectAlreadyExistsError`; existing files unchanged | "name already used" check |
| TC-A03 | Open a folder that is not a project | Folder without `project.yaml`, while P1 is open | `ProjectNotFoundError`; P1 is still open | |
| TC-A04 | Save and reload one node | Node with every field filled, LaTeX in notes, non-English text | Every field is the same after reload | |
| TC-A05 | Links are rebuilt | E1→E2, E1→E3, (E2, E3)→E4 saved; reopen | E1 children = [E2, E3]; E4 parents = [E2, E3] | rebuilding `child_ids` |
| TC-A06 | Reject a project with two roots | Open a project with two independent baselines while a valid project is active. | The open is refused and the valid project remains active. | The single-root load guard. |
| TC-A07 | Broken YAML file | One file with bad frontmatter | Other nodes load; the file is in `skipped_files` | |
| TC-A08 | Missing parent | E5 has parent "E99" | E5 loads as a root; link is in `removed_links` | |
| TC-A09 | Loop in files | E1 parent E2, E2 parent E1; P1 open before | `CycleDetectedError`; P1 is still open | **loop check on load** |
| TC-A10 | Switch project | Open P1, then open P2 | Current graph has only P2 nodes | |
| TC-A11 | Same node id twice | Two files both with `node_id: E1` | Second file skipped and reported | |
| TC-A12 | Safe, Git-friendly save | Save the same node twice | No `.tmp` file left; keys always in the same order | |
| TC-A13 | Unknown schema version | File with `schema_version: 99` | File skipped with a reason | |
| TC-A14 | Broken file keeps its id | Files E001, E002 are fine; `E003.md` has bad YAML | `reserved_ids` contains `E003`; the next new node id is `E004` | reserving ids of skipped files |

