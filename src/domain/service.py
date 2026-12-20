"""NotebookService: the only entry point for the UI."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from .errors import InvalidExperimentInputError, NoOpenProjectError
from .graph import ExperimentGraph, MergeConflicts
from .lineage import Lineage
from .node import ExperimentNode, NodeStatus
from .report import LoadReport
from .repository import NodeStorageRepository
from .search import GraphSearchEngine


class NotebookService:
    def __init__(self) -> None:
        self._repository: NodeStorageRepository | None = None
        self._graph: ExperimentGraph | None = None
        self._project_revision: int = 0

    # Part A
    def create_project(self, parent_dir: Path, name: str) -> LoadReport:
        """UC-01: Create a new empty project and make it the open project."""
        if not name or not name.strip() or "/" in name or "\\" in name:
            raise InvalidExperimentInputError("Project name must not be blank or contain '/' or '\\'")
        repository = NodeStorageRepository.create_project(parent_dir, name)
        report = LoadReport()
        graph = ExperimentGraph.from_nodes(repository.project_name(), [], report)
        self._repository = repository
        self._graph = graph
        self._project_revision += 1
        return report

    # Part A
    def open_project(self, project_dir: Path) -> LoadReport:
        """UC-01: Open or switch to an existing project; on any error the old project stays open."""
        repository = NodeStorageRepository.open_project(project_dir)
        report = LoadReport()
        nodes = repository.load_all(report)
        graph = ExperimentGraph.from_nodes(repository.project_name(), nodes, report)
        self._repository = repository
        self._graph = graph
        self._project_revision += 1
        return report

    # Part A
    def current_graph(self) -> ExperimentGraph:
        """UC-01: Return the graph of the open project or raise NoOpenProjectError."""
        if self._graph is None:
            raise NoOpenProjectError("No project is open")
        return self._graph

    # Part B
    def record_experiment(self, title: str, parameter_rows: list[tuple[str, Any]], author: str, code_file: str, equation: str, expected_outcome: str, notes: str) -> ExperimentNode:
        """UC-02: Record the baseline experiment of the open project."""
        raise NotImplementedError

    # Part B
    def branch_experiment(self, parent_id: str, title: str, override_rows: list[tuple[str, Any]], author: str, code_file: str, equation: str, expected_outcome: str, notes: str) -> ExperimentNode:
        """UC-02: Branch one parent experiment into a new PLANNED child."""
        raise NotImplementedError

    # Part B
    def update_experiment_parameters(self, node_id: str, parameter_rows: list[tuple[str, Any]]) -> ExperimentNode:
        """UC-02: Replace the parameters of an experiment that is not final."""
        raise NotImplementedError

    # Part B
    def _validate_parameter_rows(self, rows: list[tuple[str, Any]]) -> dict[str, Any]:
        """UC-02: Validate form rows and convert them to a dictionary."""
        raise NotImplementedError

    # Part C
    def preview_merge(self, parent_ids: list[str]) -> tuple[int, dict[str, Any], MergeConflicts]:
        """UC-03: Preview a merge; returns the project revision, inherited parameters and conflicts."""
        raise NotImplementedError

    # Part C
    def merge_experiments(self, project_revision: int, parent_ids: list[str], title: str, selections: dict[str, str]) -> ExperimentNode:
        """UC-03: Confirm a merge and save the new PLANNED experiment."""
        raise NotImplementedError

    # Part D
    def start_experiment(self, node_id: str) -> ExperimentNode:
        """UC-04: Start a PLANNED experiment."""
        raise NotImplementedError

    # Part D
    def record_metric(self, node_id: str, name: str, value: float) -> ExperimentNode:
        """UC-04: Record a numeric metric on an IN_PROGRESS experiment."""
        raise NotImplementedError

    # Part D
    def complete_experiment(self, node_id: str) -> ExperimentNode:
        """UC-04: Complete an IN_PROGRESS experiment that has a metric."""
        raise NotImplementedError

    # Part D
    def abandon_experiment(self, node_id: str) -> ExperimentNode:
        """UC-04: Abandon a PLANNED or IN_PROGRESS experiment."""
        raise NotImplementedError

    # Part D
    def search_experiments(self, status: NodeStatus | None = None, parameter_name: str | None = None, parameter_min: float | None = None, parameter_max: float | None = None, metric_name: str | None = None, threshold: float | None = None, keyword: str | None = None) -> list[ExperimentNode]:
        """UC-06: Search the open project with the given filters."""
        raise NotImplementedError

    # Part E
    def get_lineage(self, node_id: str) -> Lineage:
        """UC-05: Return the ancestors and descendants of a node."""
        graph = self.current_graph()
        ancestors = graph.ancestors(node_id)
        descendants = graph.descendants(node_id)
        return Lineage(
            node_id=node_id,
            ancestor_ids=[n.node_id for n in ancestors],
            descendant_ids=[n.node_id for n in descendants],
        )
