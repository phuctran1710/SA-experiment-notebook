# 02 - Use Cases

| UC | Name | Owner |
|---|---|---|
| UC-01 | Manage Projects | Part A (Phuc) |
| UC-02 | Record & Branch Experiment | Part B (Hoang) |
| UC-03 | Merge Experiments | Part C (Anh) |
| UC-04 | Run & Record Results | Part D (Trang) |
| UC-05 | Explore Lineage | Part E (An) |
| UC-06 | Search & Filter | Part D (Trang) |

The team lead (Duy) merges all parts. Please follow the same template as UC-01:
Actor, Goal, Preconditions, Trigger, Main flow, Alternative flows, Exception flows, Postconditions, Related.

---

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
5. The system checks that the graph has no loop.
6. The loaded project replaces the project that was open.
7. The system shows the graph and a load report (number of nodes, roots, skipped files).

### Alternative flows
- **A1 Switch project:** A project is already open and the researcher opens another one.
  Main flow B runs. Nothing is lost, because every change was already saved (AS-10).
- **A2 Several roots:** In step B4 more than one root is found. All trees are shown in one graph.
- **A3 Empty project:** There are no node files. An empty graph is shown. This is not an error.

### Exception flows
- **E1 Name already used (A2):** The system shows `ProjectAlreadyExistsError`. Nothing is written.
- **E2 Not a project folder (B2):** The system shows `ProjectNotFoundError`. The old project stays open.
- **E3 Broken node file (B3):** Bad YAML, a missing required field, a wrong type, or an unknown
  `schema_version`. The file is skipped and listed in the load report. Other nodes still load.
- **E4 Same node id twice (B3):** The second file is skipped and reported.
- **E5 Missing parent (B4):** A `parent_id` points to a node that does not exist.
  That link is removed and reported. The node still loads.
- **E6 Loop in files (B5):** Hand-edited files make a loop. The system shows `CycleDetectedError`.
  Nothing is replaced. The old project stays open.

### Postconditions
- Exactly one project is open, and the graph in memory matches the files on disk.
- Closing and reopening a project gives the same nodes, parameters, results, notes and links.

### Related
- Rules: no loops; `child_ids` rebuilt on load.
- Tests: TC-A01 to TC-A13.
- Classes: `NotebookService`, `NodeStorageRepository`, `ExperimentGraph`, `LoadReport`.

---

## UC-02 Record & Branch Experiment
- **Actor:** Researcher
- **Goal:** Record a planned baseline or branch one experiment to try a parameter change.
- **Preconditions:** The app is running. Save requires an open project.
- **Trigger:** The researcher selects *Record Experiment* or *Branch Experiment*.

### Main flow A - Record a baseline
1. Enter a title, parameter rows, and any optional author, code file, equation, expected outcome or Markdown notes. The form previews LaTeX.
2. The UI sends the fields and rows to NotebookService. The service validates them and allocates a project-local ID.
3. The service prepares a PLANNED root with empty parent IDs and results and a null execution timestamp.
4. The repository saves the node. The service publishes the updated graph and returns the node to the UI.

### Main flow B - Branch one experiment
1. Choose a parent in the open project. Enter a new title and any parameter overrides and optional metadata.
2. NotebookService resolves the parent in the active graph, validates the input and allocates an ID.
3. The parent creates a PLANNED child with one parent ID and an independent copy of parameters with the overrides applied. Results are empty and the execution timestamp is null.
4. The repository saves the child. The service publishes the updated graph with the new edge and returns the child.

### Alternative flows
- **A1 Another baseline:** A project can contain multiple roots.
- **A2 No overrides:** The child inherits all parent parameter values.
- **A3 Edit parameters:** Select a node and submit replacement rows. The service saves the change if the domain permits it.

### Exception flows
- **E1 No project:** Show an error before processing a change.
- **E2 Parent or edit target unavailable:** Show `NodeNotFoundError`.
- **E3 Invalid input:** Reject blank title, blank or duplicate trimmed parameter names or invalid values. Validate duplicates before converting rows to a dictionary.
- **E4 Completed parameters:** Reject a direct edit with `ParametersLockedError`. The researcher can branch to try a different setup.
- **E5 Save fails:** Report the error and retain the previous active graph.

### Postconditions
- The saved node and its lineage are available on reopen. Only parent IDs are stored. Child IDs are derived.
- Branching preserves the parent's parameter values, results and status.

### Related
- Rules: completed parameters are locked. Branch takes one parent. Merge belongs to UC-03.
- Tests: TC-B01 to TC-B08.
- Classes: `NotebookService`, `ExperimentNode`, `ExperimentGraph`, `NodeStorageRepository`.

## UC-03 Merge Experiments - Part C (to do)
## UC-04 Run & Record Results - Part D (to do)

---

## UC-05 Explore Lineage - Part E (An)
- **Actor:** Researcher
- **Goal:** Pick one experiment and see where it came from (all its ancestors, back to the
  roots) and what was built on it (all its descendants), so the researcher can decide to keep
  going in the same direction or switch to a new one (interview F5).
- **Preconditions:** A project is open (UC-01) and it has at least one node.
- **Trigger:** The researcher clicks a node in the graph, or picks a node id from the node list.

### Main flow
1. The researcher clicks node X in the graph.
2. The UI calls `NotebookService.get_lineage(X)`. The UI checks nothing itself.
3. The system checks that X is a node of the open project.
4. The system collects the ancestors of X: it follows `parent_ids` up, level by level,
   until it reaches the roots. Each ancestor is listed once, even if it can be reached by two paths.
5. The system collects the descendants of X: it follows `child_ids` down, level by level.
   Each descendant is listed once.
6. The system returns a `Lineage`: X, the ancestors (nearest first) and the descendants (nearest first).
7. The UI highlights X, its ancestors and its descendants on the graph. Other nodes are dimmed.
   Next to the graph it lists the ancestors with their status, parameters and results.
8. The researcher reads the lineage and decides what to do next: branch from X (UC-02),
   merge X with another node (UC-03), or mark X as abandoned (UC-04).

### Alternative flows
- **A1 X is a root (step 4):** X has no parents. The ancestor list is empty and the UI says
  "X is a baseline". The descendants are still shown.
- **A2 X is a leaf (step 5):** X has no children. The descendant list is empty.
- **A3 X has several parents (step 4):** X was made by a merge (UC-03). All parent lines are shown.
  A shared ancestor (for example E001 in E004 -> E002 -> E001 and E004 -> E003 -> E001) is listed once.
- **A4 X is in a second tree (step 4):** The project has several roots (AS-3). Only the tree
  that X belongs to is highlighted; the other trees are dimmed.
- **A5 ABANDONED or PLANNED nodes in the lineage (step 7):** They are shown like the others,
  with their status color. History is never hidden (AS-2).
- **A6 Pick another node:** The researcher clicks node Y. The flow starts again from step 2
  and the old highlight is replaced.
- **A7 Clear the selection:** The researcher clicks the empty background. Nothing is highlighted.

### Exception flows
- **E1 Unknown node (step 3):** X is not in the open project (for example the UI still shows an
  old id after switching projects). The system raises `NodeNotFoundError`. The UI shows the
  error and nothing is highlighted.

### Postconditions
- Nothing is changed: no node, link or file is written. Exploring lineage is read-only.
- The same project gives the same lineage after closing and reopening it (it depends only on `parent_ids`).

### Related
- Rules: the graph has no loops (checked in UC-01 and UC-03), so following parents or children
  always stops; `child_ids` is rebuilt on load (UC-01), so descendants are correct after reopening.
- Tests: TC-E rows (sent to Trang for `07_test_plan.md` in M2).
- Classes: `NotebookService.get_lineage`, `ExperimentGraph.ancestors`, `ExperimentGraph.descendants`,
  `Lineage` (method and class names proposed to Hoang for `04_class_diagram.puml`).
- Optional extras, only if M3 is done early (roadmap section 8): parameter diff with the parent;
  highlight the best path by a chosen metric.

---

## UC-06 Search & Filter - Part D (to do)
