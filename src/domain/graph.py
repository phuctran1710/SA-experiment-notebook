"""DAG structure, merge rules, and lineage traversal."""

from __future__ import annotations

from collections import deque
from copy import deepcopy
import json
import re
from typing import Any

from .errors import (
    CycleDetectedError, IneligibleMergeParentError, InvalidExperimentInputError,
    NodeNotFoundError, UnresolvedMergeConflictError,
)
from .models import ExperimentNode, LoadReport, NodeStatus

MergeConflicts = dict[str, list[tuple[str, Any]]]
_NODE_ID = re.compile(r"E[0-9]{3}\Z")


class ExperimentGraph:
    """UC-01/UC-02/UC-03/UC-05: Manage one project's DAG."""

    def __init__(self, project_name: str) -> None:
        self.project_name = project_name
        self._nodes: dict[str, ExperimentNode] = {}
        self._reserved_ids: list[str] = []

    @staticmethod
    def from_nodes(project_name: str, nodes: list[ExperimentNode], report: LoadReport) -> ExperimentGraph:
        """UC-01: Rebuild links from persisted parent IDs."""
        graph = ExperimentGraph(project_name)
        graph._nodes = {node.node_id: deepcopy(node) for node in nodes}
        graph._reserved_ids = list(report.reserved_ids)
        for node in graph._nodes.values():
            node.child_ids.clear()
        for node in graph._nodes.values():
            valid_parents = []
            for parent_id in dict.fromkeys(node.parent_ids):
                parent = graph._nodes.get(parent_id)
                if parent is None:
                    report.removed_links.append((node.node_id, parent_id))
                else:
                    valid_parents.append(parent_id)
                    parent.child_ids.append(node.node_id)
            node.parent_ids = valid_parents
        graph._check_no_cycle()
        roots = graph.roots()
        if len(roots) > 1:
            root_ids = ", ".join(node.node_id for node in roots)
            raise InvalidExperimentInputError(f"A project can have only one baseline. Found roots: {root_ids}.")
        report.roots[:] = [node.node_id for node in roots]
        return graph

    def get(self, node_id: str) -> ExperimentNode:
        """UC-02/UC-03/UC-04/UC-05: Resolve a project-local experiment."""
        if node_id not in self._nodes:
            raise NodeNotFoundError(f"{node_id} is not in the active project.")
        return self._nodes[node_id]

    def all_nodes(self) -> list[ExperimentNode]:
        """UC-01/UC-06: List experiments in a stable project order."""
        return [self._nodes[node_id] for node_id in sorted(self._nodes)]

    def roots(self) -> list[ExperimentNode]:
        """UC-01/UC-05: Return the project's baseline, if initialized."""
        return [node for node in self.all_nodes() if not node.parent_ids]

    def add_edge(self, parent_id: str, child_id: str) -> None:
        """UC-03: Add a graph link only if it preserves the DAG."""
        parent, child = self.get(parent_id), self.get(child_id)
        if self._would_create_cycle(parent_id, child_id):
            raise CycleDetectedError(f"{parent_id} → {child_id} would create a cycle.")
        if child_id not in parent.child_ids:
            parent.child_ids.append(child_id)
            child.parent_ids.append(parent_id)

    def _would_create_cycle(self, parent_id: str, child_id: str) -> bool:
        return parent_id == child_id or any(
            node.node_id == parent_id for node in self.descendants(child_id)
        )

    def _check_no_cycle(self) -> None:
        pending = {node.node_id: len(node.parent_ids) for node in self._nodes.values()}
        queue = deque(node_id for node_id, degree in pending.items() if degree == 0)
        processed = 0
        while queue:
            node = self._nodes[queue.popleft()]
            processed += 1
            for child_id in node.child_ids:
                pending[child_id] -= 1
                if pending[child_id] == 0:
                    queue.append(child_id)
        if processed != len(self._nodes):
            raise CycleDetectedError("The project contains cyclic parent links. The previous project was retained.")

    def copy_for_update(self) -> ExperimentGraph:
        """UC-02/UC-03/UC-04: Isolate changes until persistence succeeds."""
        return deepcopy(self)

    def next_node_id(self) -> str:
        """UC-01/UC-02/UC-03: Allocate a fresh ID without reusing skipped IDs."""
        occupied = {*self._nodes, *self._reserved_ids}
        highest = max((int(key[1:]) for key in occupied if _NODE_ID.fullmatch(key)), default=0)
        if highest < 999:
            return f"E{highest + 1:03}"
        for index in range(1, 1000):
            candidate = f"E{index:03}"
            if candidate not in occupied:
                return candidate
        raise InvalidExperimentInputError("All experiment IDs in this project are in use.")

    def add_node(self, node: ExperimentNode) -> None:
        """UC-02/UC-03: Add a new node with validated parent IDs."""
        if not _NODE_ID.fullmatch(node.node_id) or node.node_id in self._nodes or node.node_id in self._reserved_ids:
            raise InvalidExperimentInputError(f"{node.node_id} is not an available experiment ID.")
        if node.node_id in node.parent_ids:
            raise CycleDetectedError(f"{node.node_id} cannot be its own parent.")
        if node.child_ids or len(set(node.parent_ids)) != len(node.parent_ids):
            raise InvalidExperimentInputError("A new node requires distinct parents and no children.")
        if self._nodes and not node.parent_ids:
            raise InvalidExperimentInputError("This project already has a baseline. Branch an existing experiment.")
        parents = [self.get(parent_id) for parent_id in node.parent_ids]
        self._nodes[node.node_id] = node
        for parent in parents:
            parent.child_ids.append(node.node_id)

    def preview_merge(self, parent_ids: list[str]) -> tuple[dict[str, Any], MergeConflicts]:
        """UC-03: Identify inherited values and ordered conflict candidates."""
        if len(parent_ids) < 2 or len(set(parent_ids)) != len(parent_ids):
            raise InvalidExperimentInputError("Select at least two distinct parent experiments.")
        parents = [self.get(parent_id) for parent_id in parent_ids]
        ineligible = [node.node_id for node in parents if node.status != NodeStatus.COMPLETED]
        if ineligible:
            raise IneligibleMergeParentError(ineligible)
        candidates: MergeConflicts = {}
        for parent in parents:
            for key, value in parent.parameters.items():
                candidates.setdefault(key, []).append((parent.node_id, value))
        inherited = {}
        conflicts = {}
        for key, options in candidates.items():
            values = {json.dumps(value, sort_keys=True, ensure_ascii=False) for _, value in options}
            if len(values) == 1:
                inherited[key] = deepcopy(options[0][1])
            else:
                conflicts[key] = deepcopy(options)
        return inherited, conflicts

    def resolve_merge_parameters(self, parent_ids: list[str], selections: dict[str, str]) -> dict[str, Any]:
        """UC-03: Resolve each conflict with a value from a selected parent."""
        inherited, conflicts = self.preview_merge(parent_ids)
        unresolved = []
        for key, options in conflicts.items():
            values = dict(options)
            parent_id = selections.get(key)
            if parent_id not in values:
                unresolved.append(key)
            else:
                inherited[key] = values[parent_id]
        if unresolved:
            raise UnresolvedMergeConflictError(unresolved)
        return inherited

    def ancestors(self, node_id: str) -> list[ExperimentNode]:
        """UC-05: Return parents and earlier ancestors, nearest first."""
        return self._walk(node_id, "parent_ids")

    def descendants(self, node_id: str) -> list[ExperimentNode]:
        """UC-05: Return children and later descendants, nearest first."""
        return self._walk(node_id, "child_ids")

    def _walk(self, node_id: str, relation: str) -> list[ExperimentNode]:
        initial = self.get(node_id)
        frontier = deque(getattr(initial, relation))
        seen = {node_id}
        result = []
        while frontier:
            related_id = frontier.popleft()
            if related_id in seen:
                continue
            seen.add(related_id)
            node = self.get(related_id)
            result.append(node)
            frontier.extend(getattr(node, relation))
        return result
