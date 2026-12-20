"""NotebookService: the only entry point for the UI."""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from .errors import InvalidExperimentInputError, NoOpenProjectError, StaleMergePreviewError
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
        graph = self.current_graph()
        self._check_title(title)
        parameters = self._validate_parameter_rows(parameter_rows)
        working = graph.copy_for_update()
        node_id = working.next_node_id()
        if working.roots():
            raise InvalidExperimentInputError("The project already has a baseline; branch from it instead")
        node = ExperimentNode(
            node_id=node_id, title=title, author=author, code_file=code_file, equation=equation,
            expected_outcome=expected_outcome, parameters=parameters, notes=notes,
        )
        working.add_node(node)
        return self._save_and_publish(node, working)

    # Part B
    def branch_experiment(self, parent_id: str, title: str, override_rows: list[tuple[str, Any]], author: str, code_file: str, equation: str, expected_outcome: str, notes: str) -> ExperimentNode:
        """UC-02: Branch one parent experiment into a new PLANNED child."""
        graph = self.current_graph()
        self._check_title(title)
        overrides = self._validate_parameter_rows(override_rows)
        working = graph.copy_for_update()
        node_id = working.next_node_id()
        parent = working.get(parent_id)
        child = parent.branch_child(node_id, title, overrides, author, code_file, equation, expected_outcome, notes)
        working.add_node(child)
        return self._save_and_publish(child, working)

    # Part B
    def update_experiment_parameters(self, node_id: str, parameter_rows: list[tuple[str, Any]]) -> ExperimentNode:
        """UC-02: Replace the parameters of an experiment that is not final."""
        graph = self.current_graph()
        parameters = self._validate_parameter_rows(parameter_rows)
        working = graph.copy_for_update()
        node = working.get(node_id)
        node.update_parameters(parameters)
        return self._save_and_publish(node, working)

    # Part B
    def _validate_parameter_rows(self, rows: list[tuple[str, Any]]) -> dict[str, Any]:
        """UC-02: Validate form rows (names and scalar values) and convert them to a dictionary."""
        names: list[str] = []
        values: list[Any] = []
        for row in rows:
            if not isinstance(row, (tuple, list)) or len(row) != 2:
                raise InvalidExperimentInputError("Each parameter row must be a (name, value) pair")
            name, value = row
            if not isinstance(name, str) or not name.strip():
                raise InvalidExperimentInputError("Parameter names must not be blank")
            if isinstance(value, float):
                if not math.isfinite(value):
                    raise InvalidExperimentInputError(f"Parameter {name.strip()!r} must be a finite number")
            elif not isinstance(value, (str, int, bool)):
                raise InvalidExperimentInputError(f"Parameter {name.strip()!r} must be text, a number or true/false")
            names.append(name.strip())
            values.append(value)
        if len(set(names)) != len(names):
            raise InvalidExperimentInputError("Parameter names must be unique after trimming")
        return dict(zip(names, values))

    def _check_title(self, title: str) -> None:
        if not isinstance(title, str) or not title.strip():
            raise InvalidExperimentInputError("Title must not be blank")

    def _save_and_publish(self, node: ExperimentNode, working: ExperimentGraph) -> ExperimentNode:
        assert self._repository is not None
        self._repository.save_node(node)
        self._graph = working
        return node
    # Part C
    def preview_merge(self, parent_ids: list[str]) -> tuple[int, dict[str, Any], MergeConflicts]:
        """UC-03: Preview a merge; returns the project revision, inherited parameters and conflicts."""
        inherited, conflicts = self.current_graph().preview_merge(parent_ids)
        return self._project_revision, inherited, conflicts

    # Part C
    def merge_experiments(self, project_revision: int, parent_ids: list[str], title: str, selections: dict[str, str]) -> ExperimentNode:
        """UC-03: Confirm a merge and save the new PLANNED experiment."""
        graph = self.current_graph()
        if project_revision != self._project_revision:
            raise StaleMergePreviewError("The active project changed. Start a new merge preview.")

        working_graph = graph.copy_for_update()
        parameters = working_graph.resolve_merge_parameters(parent_ids, selections)
        self._check_title(title)
        node = ExperimentNode(
            node_id=working_graph.next_node_id(),
            title=title.strip(),
            parent_ids=list(parent_ids),
            parameters=parameters,
        )
        working_graph.add_node(node)
        return self._save_and_publish(node, working_graph)

    # Part D
    def start_experiment(self, node_id: str) -> ExperimentNode:
        """UC-04: Start a PLANNED experiment."""
        working = self.current_graph().copy_for_update()
        node = working.get(node_id)
        node.start()
        return self._save_and_publish(node, working)

    # Part D
    def record_metric(self, node_id: str, name: str, value: float) -> ExperimentNode:
        """UC-04: Record a numeric metric on an IN_PROGRESS experiment."""
        working = self.current_graph().copy_for_update()
        node = working.get(node_id)
        node.record_metric(name, value)
        return self._save_and_publish(node, working)

    # Part D
    def complete_experiment(self, node_id: str) -> ExperimentNode:
        """UC-04: Complete an IN_PROGRESS experiment that has a metric."""
        working = self.current_graph().copy_for_update()
        node = working.get(node_id)
        node.complete()
        return self._save_and_publish(node, working)

    # Part D
    def abandon_experiment(self, node_id: str) -> ExperimentNode:
        """UC-04: Abandon a PLANNED or IN_PROGRESS experiment."""
        working = self.current_graph().copy_for_update()
        node = working.get(node_id)
        node.abandon()
        return self._save_and_publish(node, working)

    # Part D
    def search_experiments(self, status: NodeStatus | None = None, parameter_name: str | None = None, parameter_min: float | None = None, parameter_max: float | None = None, metric_name: str | None = None, threshold: float | None = None, keyword: str | None = None) -> list[ExperimentNode]:
        """UC-06: Search the open project with the given filters."""
        return GraphSearchEngine.search(
            self.current_graph(), status, parameter_name, parameter_min,
            parameter_max, metric_name, threshold, keyword,
        )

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
