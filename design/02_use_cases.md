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

## UC-02 Record & Branch Experiment - Part B (to do)
## UC-03 Merge Experiments - Part C (to do)
## UC-04 Run & Record Results - Part D (to do)
## UC-05 Explore Lineage - Part E (to do)
## UC-06 Search & Filter - Part D (to do)
