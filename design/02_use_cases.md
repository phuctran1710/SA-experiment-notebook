# 02 - Use Cases

| UC | Name | Owner |
|---|---|---|
| UC-01 | Manage Projects | Part A (Phuc) |
| UC-02 | Record & Branch Experiment | Part B (Hoang) |
| UC-03 | Merge Experiments | Part C (Anh) |
| UC-04 | Run & Record Results | Part D (Trang) |
| UC-05 | Explore Lineage | Part E (An) |
| UC-06 | Search & Filter | Part D (Trang) |

Integration draft assembled from Parts A–E for owner review.

## Use Case Diagram

```plantuml
@startuml UC_Project_B
left to right direction
actor Researcher
rectangle "Experiment Notebook" {
  usecase "UC-01 Manage Projects" as UC01
  usecase "UC-02 Record & Branch Experiment" as UC02
  usecase "UC-03 Merge Experiments" as UC03
  usecase "UC-04 Run & Record Results" as UC04
  usecase "UC-05 Explore Lineage" as UC05
  usecase "UC-06 Search & Filter" as UC06
}
Researcher --> UC01
Researcher --> UC02
Researcher --> UC03
Researcher --> UC04
Researcher --> UC05
Researcher --> UC06
@enduml
```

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
- **E7 More than one root (B5):** Reject the project with `MultipleRootsError` and report the root IDs. The previous project stays open.

### Postconditions
- Exactly one project is open, and the graph in memory matches the files on disk.
- Closing and reopening a project gives the same nodes, parameters, results, notes and links.

### Related
- Rules: no loops; `child_ids` rebuilt on load.
- Tests: TC-A01 to TC-A14.
- Classes: `NotebookService`, `NodeStorageRepository`, `ExperimentGraph`, `LoadReport`.

---

## UC-02 Record & Branch Experiment
- **Actor:** Researcher
- **Goal:** Record a planned baseline or branch one experiment to try a parameter change.
- **Preconditions:** The app is running. Save requires an open project.
- **Trigger:** The researcher selects *Record Experiment* or *Branch Experiment*.

### Main flow A - Record a baseline
1. Enter a title and any optional metadata or Markdown notes. Select parameter names from the baseline dropdown or add a custom name. The form previews LaTeX.
2. The UI sends the fields and rows to NotebookService. The service validates them and allocates a project-local ID.
3. The service prepares a PLANNED root with empty parent IDs and results and a null execution timestamp.
4. The repository saves the node. The service publishes the updated graph and returns the node to the UI.

### Main flow B - Branch one experiment
1. Choose a parent in the open project and enter a title. The parameter dropdown offers the selected parent?s names and shows their inherited values when selected. Add a custom name if needed.
2. NotebookService resolves the parent in the active graph, validates the input and allocates an ID.
3. The parent creates a PLANNED child with one parent ID and an independent copy of parameters with the overrides applied. Results are empty and the execution timestamp is null.
4. The repository saves the child. The service publishes the updated graph with the new edge and returns the child.

### Alternative flows
- **A1 Project already has a baseline:** Select a parent and use the branch flow. A direct request to create a second baseline is rejected before saving.
- **A2 No overrides:** The child inherits all parent parameter values.
- **A3 Edit parameters:** Select a node and submit replacement rows. The service saves the change if the domain permits it.

### Exception flows
- **E1 No project:** Show an error before processing a change.
- **E2 Parent or edit target unavailable:** Show `NodeNotFoundError`.
- **E3 Invalid input:** Reject blank title, blank or duplicate trimmed parameter names or invalid values. Validate duplicates before converting rows to a dictionary.
- **E4 Completed or abandoned parameters:** Reject a direct edit of a COMPLETED or ABANDONED node with `ParametersLockedError`. The researcher can branch to try a different setup.
- **E5 Save fails:** Report the error and retain the previous active graph.

### Postconditions
- The saved node and its lineage are available on reopen. Only parent IDs are stored. Child IDs are derived.
- Branching preserves the parent's parameter values, results and status.

### Related
- Rules: parameters of COMPLETED and ABANDONED nodes are locked. Branch takes one parent. Merge belongs to UC-03.
- Tests: TC-B01 to TC-B10.
- Classes: `NotebookService`, `ExperimentNode`, `ExperimentGraph`, `NodeStorageRepository`.

---

## UC-03 Merge Experiments

- **Actor:** Researcher
- **Goal:** Plan a new experiment using parameters from two or more completed experiments and preserve its lineage.
- **Preconditions:** The notebook is running.
- **Trigger:** The researcher chooses *Merge Experiments*.
- **Source:** Interview finding F4 and assumption AS-4 in the problem brief.

### Main flow

1. The system shows the experiments in the active project. The researcher selects at least two distinct `COMPLETED` experiments as parents and supplies a title for the new experiment.
2. The system verifies that each selected parent is `COMPLETED` and compares the values supplied for each parameter key. If the parents that supply a key all give it the same value, the system inherits that value. If they supply different values, the system shows the key with the available values and their source parents.
3. The researcher chooses one of the displayed values for each conflicting key and confirms the merge.
4. The system checks that the preview is still valid for the active project. It revalidates that the selected parents belong to that project and that all are `COMPLETED`. It checks that every conflict is resolved, prepares a new `PLANNED` experiment with the merged parameters, the selected `parent_ids`, empty `results` and `executed_at` unset, and validates the new links against the graph rules.
5. The system saves the new experiment as a Markdown file. It publishes the updated graph after the save succeeds and shows the new node with its incoming links.

### Alternative flow

- **A1 No parameter conflicts (step 2):** The system shows the inherited configuration. The researcher confirms without making conflict selections, and the flow resumes at step 4.
- **A2 Key absent from some parents (step 2):** A parent that lacks a key contributes no value for it. For example, if one parent supplies `dropout = 0.2` and the other omits `dropout`, the preview includes `dropout = 0.2` without asking the researcher to choose.
- **A3 Switch project before confirmation (between steps 2 and 4):** When UC-01 successfully switches the active project, the system immediately clears the merge preview and its unsubmitted choices. The researcher selects parents again in the active project to start a new preview.

### Exception flows

- **E1 No active project (step 1):** The system reports `NoOpenProjectError`.
- **E2 Fewer than two distinct parents (step 2):** The system asks the researcher to select at least two different experiments.
- **E3 Parent unavailable (step 2 or 4):** An ID that is absent from the active project raises `NodeNotFoundError`.
- **E4 Conflict unresolved (step 4):** The system reports `UnresolvedMergeConflictError` with the keys that still need a valid choice. The dialog keeps the researcher's existing valid choices. After choosing the remaining values, the researcher can confirm again.
- **E5 Invalid link (step 4):** If a candidate link would create a cycle, the graph raises `CycleDetectedError`.
- **E6 Save fails (step 5):** The system reports the storage error and keeps the previous active graph.
- **E7 Ineligible parent (step 2 or 4):** If any selected parent has status `PLANNED`, `IN_PROGRESS` or `ABANDONED`, the system reports `IneligibleMergeParentError` and identifies the affected parents. The researcher can choose `COMPLETED` replacements.
- **E8 Stale preview (step 4):** If a confirmation from the previous project activation reaches the system, it reports `StaleMergePreviewError` before resolving parent IDs and asks the researcher to start a new preview.

### Postconditions

- **Success:** The new experiment is saved and visible with one incoming link from each selected parent. The parents retain their parameters, results and status. The repository persists `parent_ids`, and reopening the project rebuilds the corresponding child links.
- **Failure:** The graph and saved experiment files remain as they were before the attempt.

### Example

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

### Related

- **Requirements:** R5 (acyclic graph), R7 (merge experiments).
- **Related use cases:** UC-01 (load and rebuild links), UC-04 (start and record results), UC-05 (explore lineage).
- **Tests:** TC-C01 to TC-C14.
- **Cross-part dependency:** Coordinate project-switch invalidation with Part A's UC-01 project activation flow.

---

## UC-04 Run & Record Results
- **Actor:** Researcher
- **Goal:** Start an experiment, record numeric metrics, and complete or abandon it.
- **Preconditions:** A project is open and the selected experiment exists in the current graph.
- **Trigger:** The researcher selects an experiment and chooses *Start*, *Record Metric*, *Complete*, or *Abandon*.

### Main flow
1. The researcher selects a PLANNED experiment and chooses *Start*.
2. The system changes the status to IN_PROGRESS and saves the node.
3. The researcher enters a metric name and numeric value.
4. The system validates the metric and records it in `results`.
5. The system saves the updated node and displays the metric.
6. The researcher may repeat steps 3-5 to record more metrics.
7. The researcher chooses *Complete*.
8. The system checks that the experiment is IN_PROGRESS and `results` contains at least one metric.
9. The system changes the status to COMPLETED, sets `executed_at`, locks it and locks the parameters.
10. The system saves the updated node and displays its results.

### Alternative flows
- **A1 Continue an experiment:** If the experiment is already IN_PROGRESS, the researcher can record metrics or complete it.
- **A2 Update a metric:** If the researcher enters a metric name already in `results`, the system updates its value.
- **A3 Abandon an experiment:** The researcher chooses *Abandon* on a PLANNED or IN_PROGRESS experiment. The system changes its status to ABANDONED, retains recorded results, locks parameters and saves the node.
- **A4 Continue later:** An IN_PROGRESS experiment can be left and resumed later with its saved results.

### Exception flows
- **E1 No open project:** The system raises `NoOpenProjectError`.
- **E2 Unknown node:** The system raises `NodeNotFoundError`.
- **E3 Invalid state:** The system rejects the operation and raises `InvalidStateTransitionError`.
- **E4 No metrics:** Completing an experiment with empty `results` raises `MissingMetricError`. The status stays IN_PROGRESS and `executed_at` stays unchanged.
- **E5 Invalid metric:** An empty metric name, a non-numeric value, `NaN`, `inf` or `-inf` raises `InvalidMetricError`.
- **E6 Save failure:** The system reports `OSError` and keeps the previous active graph.

### Postconditions
- Successful changes are saved to the experiment's Markdown file.
- A COMPLETED experiment has at least one metric.
- COMPLETED and ABANDONED are final states with locked parameters.
- A rejected operation leaves the previous experiment unchanged.

### Related
- UC-01 Manage Projects
- UC-02 Record & Branch Experiment
- UC-05 Explore Lineage
- UC-06 Search & Filter

## UC-05 Explore Lineage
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
   Next to the graph it lists the ancestors and the descendants with their status, parameters and results.
8. The researcher reads the lineage and decides what to do next: branch from X (UC-02),
   merge X with another node (UC-03), or mark X as abandoned (UC-04).

### Alternative flows
- **A1 X is a root (step 4):** X has no parents. The ancestor list is empty and the UI says
  "X is a baseline". The descendants are still shown.
- **A2 X is a leaf (step 5):** X has no children. The descendant list is empty.
- **A3 X has several parents (step 4):** X was made by a merge (UC-03). All parent lines are shown.
  A shared ancestor (for example E001 in E004 -> E002 -> E001 and E004 -> E003 -> E001) is listed once.
- **A4 Switch project:** Inspect lineage in the newly opened project. Experiments in other projects stay outside the current graph.
- **A5 ABANDONED or PLANNED nodes in the lineage (step 7):** They are shown like the others,
  with their status color. History is never hidden (AS-2).
- **A6 Pick another node:** The researcher clicks node Y. The flow starts again from step 2
  and the old highlight is replaced.
- **A7 Clear the selection:** The researcher presses the Clear selection button. Nothing is highlighted.

### Exception flows
- **E1 Unknown node (step 3):** X is not in the open project (for example the UI still shows an
  old id after switching projects). The system raises `NodeNotFoundError`. The UI shows the
  error and nothing is highlighted.
- **E2 No open project (step 3):** No project is open. The system raises `NoOpenProjectError`. The UI shows
  the error. Nothing is written.

### Postconditions
- Nothing is changed: no node, link or file is written. Exploring lineage is read-only.
- The same project gives the same lineage after closing and reopening it (it depends only on `parent_ids`).

### Related
- Rules: the graph has no loops (checked in UC-01 and UC-03), so following parents or children
  always stops; `child_ids` is rebuilt on load (UC-01), so descendants are correct after reopening.
- Tests: TC-E01 to TC-E07 (integration draft for Part E review).
- Classes: `NotebookService.get_lineage`, `ExperimentGraph.ancestors`, `ExperimentGraph.descendants`,
  `Lineage`.
- Optional extras, only if M3 is done early (roadmap section 6): parameter diff with the parent;
  highlight the best path by a chosen metric.

---

## UC-06 Search & Filter
- **Actor:** Researcher
- **Goal:** Find experiments in the current project by status, parameter range, metric threshold or keyword in notes.
- **Preconditions:** A project is open and its experiment graph is loaded.
- **Trigger:** The researcher enters a keyword or changes a search filter.

### Main flow
1. The researcher opens the search and filter panel.
2. The researcher enters one or more criteria: status, parameter name and range, metric name and minimum value, or a keyword in notes.
3. The system validates the criteria.
4. The system gets all nodes from the current graph.
5. The system checks each node against the active criteria.
6. The system includes a node only if it matches every active criterion.
7. The system displays the matching experiments.
8. The researcher may select a result to inspect it or explore its lineage.

### Alternative flows
- **A1 No matches:** The system returns an empty list and displays "No matching experiments".
- **A2 Missing or invalid numeric data:** A node is excluded if the requested parameter or metric is missing, non-numeric or non-finite. Numeric strings and booleans are excluded.
- **A3 Keyword search:** Matching ignores uppercase and lowercase differences.
- **A4 Range boundaries:** Values equal to the minimum or maximum are included.

### Exception flows
- **E1 No open project:** The system raises `NoOpenProjectError`.
- **E2 Invalid range:** If minimum is greater than maximum, the system raises `InvalidSearchCriteriaError`.
- **E3 Invalid criteria:** A parameter filter requires a name and at least one bound. A metric filter requires a name and a threshold. Incomplete filters and non-numeric or non-finite bounds or thresholds raise `InvalidSearchCriteriaError`.
- **E4 No active criteria:** Calling search without criteria raises `InvalidSearchCriteriaError`. Blank keywords count as absent. Clearing all filters and submitting search takes this path.

### Postconditions
- The displayed nodes match all active criteria.
- Search uses only nodes in the current project.
- The UI treats returned nodes as read-only and uses them to display search results.
- The graph, node data and files are unchanged.

### Related
- UC-01 Manage Projects
- UC-04 Run & Record Results
- UC-05 Explore Lineage
