"""Application boundary for the experiment notebook."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from threading import RLock
from typing import Any, Callable

from .errors import InvalidExperimentInputError, NoOpenProjectError, StaleMergePreviewError
from .graph import ExperimentGraph, MergeConflicts
from .models import ExperimentNode, Lineage, LoadReport, NodeStatus, _valid_value
from .repository import NodeStorageRepository
from .search import GraphSearchEngine


class NotebookService:
    """UC-01 through UC-06: Coordinate project operations and persistence."""

    def __init__(self) -> None:
        self._repository: NodeStorageRepository | None = None
        self._graph: ExperimentGraph | None = None
        self._project_revision = 0
        self._lock = RLock()

    def create_project(self, parent_dir: Path, name: str) -> LoadReport:
        """UC-01: Create and activate a fresh project."""
        with self._lock:
            repository = NodeStorageRepository.create_project(parent_dir, name)
            self._activate(repository, ExperimentGraph(repository.project_name()))
            return LoadReport()

    def open_project(self, project_dir: Path) -> LoadReport:
        """UC-01: Activate a fully validated project and report load issues."""
        with self._lock:
            repository = NodeStorageRepository.open_project(project_dir)
            report = LoadReport()
            nodes = repository.load_all(report)
            working = ExperimentGraph.from_nodes(repository.project_name(), nodes, report)
            self._activate(repository, working)
            return report

    def _activate(self, repository: NodeStorageRepository, graph: ExperimentGraph) -> None:
        self._repository, self._graph = repository, graph
        self._project_revision += 1

    def current_graph(self) -> ExperimentGraph:
        """UC-01 through UC-06: Obtain the active project's DAG."""
        graph = self._graph
        if graph is None:
            raise NoOpenProjectError("Open or create a project first.")
        return graph

    def record_experiment(
        self, title: str, parameter_rows: list[tuple[str, Any]], author: str,
        code_file: str, equation: str, expected_outcome: str, notes: str,
    ) -> ExperimentNode:
        """UC-02: Save a new baseline."""
        with self._lock:
            staged = self.current_graph().copy_for_update()
            parameters = self._validate_parameter_rows(parameter_rows)
            node = ExperimentNode(
                staged.next_node_id(), _title(title), author=author, code_file=code_file,
                equation=equation, expected_outcome=expected_outcome, notes=notes, parameters=parameters,
            )
            staged.add_node(node)
            return self._save(staged, node)

    def branch_experiment(
        self, parent_id: str, title: str, override_rows: list[tuple[str, Any]],
        author: str, code_file: str, equation: str, expected_outcome: str, notes: str,
    ) -> ExperimentNode:
        """UC-02: Save a planned variant of one experiment."""
        with self._lock:
            staged = self.current_graph().copy_for_update()
            parent = staged.get(parent_id)
            overrides = self._validate_parameter_rows(override_rows)
            node = parent.branch_child(
                staged.next_node_id(), _title(title), overrides, author, code_file, equation, expected_outcome, notes,
            )
            staged.add_node(node)
            return self._save(staged, node)

    def update_experiment_parameters(self, node_id: str, parameter_rows: list[tuple[str, Any]]) -> ExperimentNode:
        """UC-02: Validate and persist a parameter edit."""
        return self._save_update(node_id, lambda node: node.update_parameters(self._validate_parameter_rows(parameter_rows)))

    def _validate_parameter_rows(self, rows: list[tuple[str, Any]]) -> dict[str, Any]:
        parameters: dict[str, Any] = {}
        for name, value in rows:
            if not isinstance(name, str) or not name.strip():
                raise InvalidExperimentInputError("Every parameter needs a name.")
            key = name.strip()
            if key in parameters:
                raise InvalidExperimentInputError(f"Parameter {key} was entered more than once.")
            if not _valid_value(value):
                raise InvalidExperimentInputError(f"Parameter {key} must be a JSON-compatible value.")
            parameters[key] = value
        return deepcopy(parameters)

    def preview_merge(self, parent_ids: list[str]) -> tuple[int, dict[str, Any], MergeConflicts]:
        """UC-03: Preview values within the current project activation."""
        with self._lock:
            parameters, conflicts = self.current_graph().preview_merge(parent_ids)
            return self._project_revision, parameters, conflicts

    def merge_experiments(
        self, project_revision: int, parent_ids: list[str], title: str, selections: dict[str, str],
    ) -> ExperimentNode:
        """UC-03: Save a planned node after validating all merge selections."""
        with self._lock:
            graph = self.current_graph()
            if project_revision != self._project_revision:
                raise StaleMergePreviewError("The active project changed. Preview the merge again.")
            parameters = graph.resolve_merge_parameters(parent_ids, selections)
            staged = graph.copy_for_update()
            node = ExperimentNode(
                staged.next_node_id(), _title(title), parent_ids=list(parent_ids), parameters=parameters,
            )
            staged.add_node(node)
            return self._save(staged, node)

    def start_experiment(self, node_id: str) -> ExperimentNode:
        """UC-04: Persist a transition to IN_PROGRESS."""
        return self._save_update(node_id, ExperimentNode.start)

    def record_metric(self, node_id: str, name: str, value: float) -> ExperimentNode:
        """UC-04: Persist a metric for an active experiment."""
        return self._save_update(node_id, lambda node: node.record_metric(name, value))

    def complete_experiment(self, node_id: str) -> ExperimentNode:
        """UC-04: Persist a transition to COMPLETED."""
        return self._save_update(node_id, ExperimentNode.complete)

    def abandon_experiment(self, node_id: str) -> ExperimentNode:
        """UC-04: Persist a transition to ABANDONED."""
        return self._save_update(node_id, ExperimentNode.abandon)

    def search_experiments(
        self, status: NodeStatus | None = None, parameter_name: str | None = None,
        min_value: float | None = None, max_value: float | None = None, metric_name: str | None = None,
        threshold: float | None = None, keyword: str | None = None,
    ) -> list[ExperimentNode]:
        """UC-06: Filter the active project without changing it."""
        with self._lock:
            return deepcopy(GraphSearchEngine().search(
                self.current_graph(), status, parameter_name, min_value, max_value, metric_name, threshold, keyword,
            ))

    def get_lineage(self, node_id: str) -> Lineage:
        """UC-05: Find ancestors and descendants in the current project."""
        with self._lock:
            graph = self.current_graph()
            ancestors = graph.ancestors(node_id)
            descendants = graph.descendants(node_id)
            return Lineage(node_id, [node.node_id for node in ancestors], [node.node_id for node in descendants])

    def _save_update(self, node_id: str, change: Callable[[ExperimentNode], None]) -> ExperimentNode:
        with self._lock:
            staged = self.current_graph().copy_for_update()
            node = staged.get(node_id)
            change(node)
            return self._save(staged, node)

    def _save(self, staged: ExperimentGraph, node: ExperimentNode) -> ExperimentNode:
        repository = self._repository
        if repository is None:
            raise NoOpenProjectError("Open or create a project first.")
        repository.save_node(node)
        self._graph = staged
        return deepcopy(node)


def _title(value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise InvalidExperimentInputError("Enter an experiment title.")
    return value.strip()
