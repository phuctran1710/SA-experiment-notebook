# Part D – Methods and Exceptions

## Proposed methods

### ExperimentNode

- `start() -> None`
  - Start a PLANNED experiment by changing its status to IN_PROGRESS.
- `record_metric(name: str, value: float) -> None`
  - Record or update a finite numeric metric while the experiment is IN_PROGRESS.
- `complete() -> None`
  - Complete an IN_PROGRESS experiment only when `results` contains at least one metric.
  - Set `executed_at` when completion succeeds.
- `abandon() -> None`
  - Abandon a PLANNED or IN_PROGRESS experiment and lock its parameters.

### NotebookService

- `start_experiment(node_id: str) -> ExperimentNode`
- `record_metric(node_id: str, name: str, value: float) -> ExperimentNode`
- `complete_experiment(node_id: str) -> ExperimentNode`
- `abandon_experiment(node_id: str) -> ExperimentNode`
- `search_experiments(
    status: NodeStatus | None = None,
    parameter_name: str | None = None,
    parameter_min: float | None = None,
    parameter_max: float | None = None,
    metric_name: str | None = None,
    threshold: float | None = None,
    keyword: str | None = None
) -> list[ExperimentNode]`
  - Search the active graph by status, parameter range, metric threshold and notes keyword.

### GraphSearchEngine

- Static method `search(
    graph: ExperimentGraph,
    status: NodeStatus | None = None,
    parameter_name: str | None = None,
    parameter_min: float | None = None,
    parameter_max: float | None = None,
    metric_name: str | None = None,
    threshold: float | None = None,
    keyword: str | None = None
) -> list[ExperimentNode]`
  - Apply all active search criteria to nodes in the current graph.
  - Return matching nodes without changing graph data.

## Proposed exceptions

- `InvalidStateTransitionError`
  - Requested lifecycle operation is not allowed in the node's current state.
- `MissingMetricError`
  - Completion was requested while `results` is empty.
- `InvalidMetricError`
  - The metric name is empty, or the value is non-numeric or non-finite (`NaN`, `inf`, or `-inf`).
- `InvalidSearchCriteriaError`
  - Search has no active criteria, an incomplete numeric filter, a non-numeric or non-finite bound or threshold, or `parameter_min` greater than `parameter_max`.

## Existing exceptions to reuse

- `NoOpenProjectError`
- `NodeNotFoundError`
- `OSError`
  - `NodeStorageRepository.save_node` propagates filesystem failures. `NotebookService` keeps the previous active graph.

## Design Decisions

- A PLANNED or IN_PROGRESS experiment can be abandoned. Existing results are retained and parameters are locked.
- A successful completion sets and locks `executed_at`. A rejected completion leaves it unchanged.
- Recording a metric with an existing name replaces its previous value while the experiment is IN_PROGRESS.
- Search combines all active filters using AND. Parameter bounds are inclusive, metric thresholds use `>=`, and notes keyword matching is case-insensitive.

## Sequence Diagrams

### SD-04a - Start Experiment or Record a Metric

```plantuml
@startuml SD-04a_start_record_metric
actor Researcher
boundary NiceGUI as UI
control NotebookService as S
entity "Active ExperimentGraph" as G
entity "Working ExperimentGraph" as W
entity ExperimentNode as N
participant NodeStorageRepository as R

Researcher -> UI : Click Start or Record Metric
alt Start
  UI -> S : start_experiment(node_id)
else Record Metric
  UI -> S : record_metric(node_id, name, value)
end

S -> S : current_graph()
S -> G : copy_for_update()
G --> S : working graph
S -> W : get(node_id)
W --> S : working node

alt Start
  S -> N : start()
  note right of N : Requires PLANNED
else Record Metric
  S -> N : record_metric(name, value)
  note right of N : Requires IN_PROGRESS and a valid metric
end

alt Invalid state or metric
  N --> S : domain error
  S --> UI : show error
else Operation accepted
  N --> S : success
  S -> R : save_node(node)
  alt Save succeeded
    R --> S : saved
    note over S : Publish the working graph
    S --> UI : updated node
  else Save failed
    R --> S : OSError
    S --> UI : show error and retain the active graph
  end
end
@enduml
```

### SD-04b - Complete or Abandon an Experiment

```plantuml
@startuml SD-04b_complete_abandon
actor Researcher
boundary NiceGUI as UI
control NotebookService as S
entity "Active ExperimentGraph" as G
entity "Working ExperimentGraph" as W
entity ExperimentNode as N
participant NodeStorageRepository as R

Researcher -> UI : Click Complete or Abandon
alt Complete
  UI -> S : complete_experiment(node_id)
else Abandon
  UI -> S : abandon_experiment(node_id)
end

S -> S : current_graph()
S -> G : copy_for_update()
G --> S : working graph
S -> W : get(node_id)
W --> S : working node

alt Complete
  S -> N : complete()
  note right of N
    Requires IN_PROGRESS and at least one metric.
    Sets and locks executed_at on success.
  end note
else Abandon
  S -> N : abandon()
  note right of N
    Requires PLANNED or IN_PROGRESS.
    Retains existing results and locks parameters.
  end note
end

alt Missing metric on completion
  N --> S : MissingMetricError
  S --> UI : show error and keep IN_PROGRESS
else Invalid state
  N --> S : InvalidStateTransitionError
  S --> UI : show error
else Operation accepted
  N --> S : success
  S -> R : save_node(node)
  alt Save succeeded
    R --> S : saved
    note over S : Publish the working graph
    S --> UI : updated node
  else Save failed
    R --> S : OSError
    S --> UI : show error and retain the active graph
  end
end
@enduml
```

### SD-06 - Search and Filter Experiments

```plantuml
@startuml SD-06_search_filter
actor Researcher
boundary NiceGUI as UI
control NotebookService as S
control GraphSearchEngine as E
entity "Active ExperimentGraph" as G

Researcher -> UI : Change a search filter
UI -> S : search_experiments(status, parameter_name,\nparameter_min, parameter_max, metric_name, threshold, keyword)
S -> S : current_graph()

alt No project is open
  S --> UI : NoOpenProjectError
else Project is open
  S -> E : GraphSearchEngine.search(graph, status, parameter_name,\nparameter_min, parameter_max, metric_name, threshold, keyword)
  alt Invalid filters
    E --> S : InvalidSearchCriteriaError
    S --> UI : show validation error
  else Valid filters
    E -> G : all_nodes()
    G --> E : nodes in the active project
    note over E : Include nodes that match every active filter
    E --> S : matching nodes
    S --> UI : matching nodes
    note over UI : Treat returned nodes as read-only
    alt No matches
      UI --> Researcher : Show "No matching experiments"
    else Matches found
      UI --> Researcher : Display matching experiments
    end
  end
end
@enduml
```

## Test Cases

| ID | What we test | Setup | Expected result | Fails if this rule is removed |
|---|---|---|---|---|
| TC-D01 | Start a planned experiment | Start a PLANNED node | Status becomes IN_PROGRESS | |
| TC-D02 | Record a metric | Record `accuracy = 0.95` on an IN_PROGRESS node | `results` contains `accuracy: 0.95`; status stays IN_PROGRESS | |
| TC-D03 | Complete with a metric | Complete an IN_PROGRESS node with `accuracy = 0.95` and unset `executed_at` | Status becomes COMPLETED and `executed_at` is set and locked | |
| TC-D04 | Reject completion without a metric | Complete an IN_PROGRESS node with empty `results` | `MissingMetricError`; status, results and `executed_at` stay unchanged | Completion requires at least one metric |
| TC-D05 | Abandon a running experiment | Abandon an IN_PROGRESS node with a saved metric | Status becomes ABANDONED; the saved metric is retained | |
| TC-D06 | Reject changes to final states | Attempt to start a COMPLETED node and an ABANDONED node | Both attempts raise `InvalidStateTransitionError`; nodes stay unchanged | Final states cannot be restarted |
| TC-D07 | Filter by status | E001 is COMPLETED and E002 is PLANNED; filter by COMPLETED | Only E001 matches | Status filter |
| TC-D08 | Filter by parameter range | E001 has `learning_rate = 0.01`, E002 has `0.1`; search from `0.001` to `0.01` | Only E001 matches, including the upper boundary | Parameter range filter |
| TC-D09 | Filter by metric threshold | E001 has `accuracy = 0.95`, E002 has no accuracy; search for `accuracy >= 0.95` | Only E001 matches | Metric threshold filter |
| TC-D10 | Filter by notes keyword | E001 notes contain `CNN model`; E002 notes contain `Baseline`; search for `cnn` | Only E001 matches | Case-insensitive notes search |
| TC-D11 | Combine filters | E001 is COMPLETED with CNN in notes, E002 is COMPLETED without CNN, E003 is IN_PROGRESS with CNN | Filtering by COMPLETED and CNN returns only E001 | All active filters must match |
| TC-D12 | Abandon a planned experiment | Abandon a PLANNED node with empty results and unset `executed_at` | Status becomes ABANDONED; results stay empty and `executed_at` stays unset | |
| TC-D13 | Replace an existing metric | Record accuracy again on the same IN_PROGRESS node | The new metric replaces the previous value; status is unchanged | |
| TC-D14 | Reject invalid metric data | On an IN_PROGRESS node, try an empty metric name and try values `"0.95"`, `NaN`, `inf` and `-inf` with a valid name | Each attempt raises `InvalidMetricError` and leaves the metrics unchanged | Metric input validation |
| TC-D15 | Reject invalid search criteria | Search with no criteria, a blank keyword alone, an incomplete numeric filter, or `parameter_min` above `parameter_max` | Each search raises `InvalidSearchCriteriaError` and leaves the graph unchanged | Search criteria validation |

## State Diagram

```plantuml
@startuml Part_D_Experiment_Lifecycle
title Experiment lifecycle (UC-04)

[*] --> PLANNED
PLANNED --> IN_PROGRESS : start()
PLANNED --> ABANDONED : abandon()
IN_PROGRESS --> IN_PROGRESS : record_metric(name, value) [valid metric]
IN_PROGRESS --> COMPLETED : complete() [results contains at least one metric]\n/ set and lock executed_at
IN_PROGRESS --> ABANDONED : abandon()

note right of IN_PROGRESS
  If results is empty, complete() raises MissingMetricError.
  Status, results and executed_at stay unchanged.
end note

note right of COMPLETED
  Final state. Parameters and executed_at are locked.
end note

note right of ABANDONED
  Final state. Parameters are locked and recorded metrics are retained.
end note
@enduml
```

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


## CRC Cards
### GraphSearchEngine (SP) - UC-06
| Responsibilities | Collaborators |
|---|---|
| Search experiments in the current project | ExperimentGraph |
| Filter experiments by status | ExperimentNode |
| Filter experiments by numeric parameter range | ExperimentNode |
| Filter experiments by metric threshold | ExperimentNode |
| Match keywords in experiment notes | ExperimentNode |
| Validate search criteria | |
| Combine all active criteria using AND | |
| Return matching nodes without modifying the graph | ExperimentGraph |

### ExperimentNode (IH) - UC-04 responsibilities
| Responsibilities | Collaborators |
|---|---|
| Maintain the experiment lifecycle status | NodeStatus |
| Start a PLANNED experiment | |
| Record numeric metrics while IN_PROGRESS | |
| Require at least one metric before completion | |
| Complete or abandon an experiment and lock its parameters | NodeStatus |
| Set the execution timestamp when completing an experiment | |

### NotebookService (CT) - UC-04 and UC-06 responsibilities
| Responsibilities | Collaborators |
|---|---|
| Resolve the active project and selected experiment | ExperimentGraph |
| Stage experiment changes on a working graph | ExperimentGraph, ExperimentNode |
| Delegate lifecycle operations to the selected node | ExperimentNode |
| Save a changed node before publishing the working graph | NodeStorageRepository |
| Coordinate search requests | GraphSearchEngine |
| Return matching experiments for read-only display or pass domain errors to the UI | GraphSearchEngine |
