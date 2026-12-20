"""ExperimentGraph (design/04_class_diagram.puml)."""
from __future__ import annotations

import copy
import re
from typing import Any

from .errors import (
    CycleDetectedError,
    IneligibleMergeParentError,
    InvalidExperimentInputError,
    MultipleRootsError,
    NodeNotFoundError,
    UnresolvedMergeConflictError,
)
from .node import ExperimentNode, NodeStatus
from .report import LoadReport

# Shorthand from the design note: dict[str, list[tuple[str, Any]]].
MergeConflicts = dict[str, list[tuple[str, Any]]]

_ID_NUMBER = re.compile(r"^E(\d+)$")


class ExperimentGraph:
    def __init__(self, project_name: str):
        self.project_name = project_name
        self._nodes: dict[str, ExperimentNode] = {}
        self._reserved_ids: list[str] = []

    # Part A
    @staticmethod
    def from_nodes(project_name: str, nodes: list[ExperimentNode], report: LoadReport) -> ExperimentGraph:
        """UC-01: Build the graph, rebuild child_ids, drop missing-parent links, check loops and the single root."""
        graph = ExperimentGraph(project_name)
        for node in nodes:
            graph._nodes[node.node_id] = node
            node.child_ids = []
        for node in graph._nodes.values():
            kept: list[str] = []
            for parent_id in node.parent_ids:
                if parent_id not in graph._nodes:
                    report.removed_links.append((node.node_id, parent_id))
                elif parent_id not in kept:
                    kept.append(parent_id)
            node.parent_ids = kept
        for node in graph._nodes.values():
            for parent_id in node.parent_ids:
                graph._nodes[parent_id].child_ids.append(node.node_id)
        graph._check_no_cycle()
        root_ids = [n.node_id for n in graph.roots()]
        if len(root_ids) > 1:
            raise MultipleRootsError(root_ids)
        report.roots = root_ids
        graph._reserved_ids = list(report.reserved_ids)
        return graph

    # Part A
    def get(self, node_id: str) -> ExperimentNode:
        """UC-01: Return a node of this project or raise NodeNotFoundError."""
        try:
            return self._nodes[node_id]
        except KeyError:
            raise NodeNotFoundError(node_id) from None

    # Part A
    def all_nodes(self) -> list[ExperimentNode]:
        """UC-01: Return every node of this project."""
        return list(self._nodes.values())

    # Part A
    def roots(self) -> list[ExperimentNode]:
        """UC-01: Return the nodes that have no parent."""
        return [n for n in self._nodes.values() if not n.parent_ids]

    # Part A
    def _check_no_cycle(self) -> None:
        indegree = {nid: len(n.parent_ids) for nid, n in self._nodes.items()}
        queue = [nid for nid, d in indegree.items() if d == 0]
        seen = 0
        while queue:
            nid = queue.pop()
            seen += 1
            for child_id in self._nodes[nid].child_ids:
                indegree[child_id] -= 1
                if indegree[child_id] == 0:
                    queue.append(child_id)
        if seen != len(self._nodes):
            looped = sorted(nid for nid, d in indegree.items() if d > 0)
            raise CycleDetectedError("Loop between nodes: " + ", ".join(looped))

    # Part A
    def _would_create_cycle(self, parent_id: str, child_id: str) -> bool:
        if parent_id == child_id:
            return True
        stack = [child_id]
        visited: set[str] = set()
        while stack:
            current = stack.pop()
            if current == parent_id:
                return True
            if current in visited or current not in self._nodes:
                continue
            visited.add(current)
            stack.extend(self._nodes[current].child_ids)
        return False

    # Part B
    def copy_for_update(self) -> ExperimentGraph:
        """UC-02: Return a detached working copy that keeps the reserved ids."""
        clone = ExperimentGraph(self.project_name)
        clone._nodes = {node_id: copy.deepcopy(node) for node_id, node in self._nodes.items()}
        clone._reserved_ids = list(self._reserved_ids)
        return clone

    def next_node_id(self) -> str:
        """UC-02: Allocate an unused node id; skips loaded ids and reserved ids."""
        numbers = [0]
        for node_id in list(self._nodes) + self._reserved_ids:
            match = _ID_NUMBER.match(node_id)
            if match:
                numbers.append(int(match.group(1)))
        return f"E{max(numbers) + 1:03d}"

    # Part B
    def add_node(self, node: ExperimentNode) -> None:
        """UC-02: Validate the id and parent ids, then add the node and its links."""
        if not isinstance(node.node_id, str) or not _ID_NUMBER.match(node.node_id):
            raise InvalidExperimentInputError(f"Invalid node id: {node.node_id!r}")
        if node.node_id in self._nodes or node.node_id in self._reserved_ids:
            raise InvalidExperimentInputError(f"Node id {node.node_id} is already used")
        for parent_id in node.parent_ids:
            if parent_id not in self._nodes:
                raise NodeNotFoundError(parent_id)
        node.parent_ids = list(dict.fromkeys(node.parent_ids))
        node.child_ids = []
        self._nodes[node.node_id] = node
        for parent_id in node.parent_ids:
            self._nodes[parent_id].child_ids.append(node.node_id)

    # Part C
    def add_edge(self, parent_id: str, child_id: str) -> None:
        """UC-03: Add a parent-child link; raise CycleDetectedError if it would make a loop."""
        parent = self.get(parent_id)
        child = self.get(child_id)
        if self._would_create_cycle(parent_id, child_id):
            raise CycleDetectedError(f"Link {parent_id} -> {child_id} would create a cycle")
        if child_id not in parent.child_ids:
            parent.child_ids.append(child_id)
            child.parent_ids.append(parent_id)

    # Part C
    def preview_merge(self, parent_ids: list[str]) -> tuple[dict[str, Any], MergeConflicts]:
        """UC-03: Preview inherited parameters and conflicts for a merge."""
        if len(parent_ids) < 2 or len(set(parent_ids)) != len(parent_ids):
            raise InvalidExperimentInputError("Select at least two distinct parent experiments")

        parents = [self.get(parent_id) for parent_id in parent_ids]
        ineligible = [parent.node_id for parent in parents if parent.status is not NodeStatus.COMPLETED]
        if ineligible:
            raise IneligibleMergeParentError(ineligible)

        candidates: MergeConflicts = {}
        for parent in parents:
            for key, value in parent.parameters.items():
                candidates.setdefault(key, []).append((parent.node_id, value))

        inherited: dict[str, Any] = {}
        conflicts: MergeConflicts = {}
        for key, options in candidates.items():
            first_value = options[0][1]
            if all(type(value) is type(first_value) and value == first_value for _, value in options):
                inherited[key] = copy.deepcopy(first_value)
            else:
                conflicts[key] = copy.deepcopy(options)
        return inherited, conflicts

    # Part C
    def resolve_merge_parameters(self, parent_ids: list[str], selections: dict[str, str]) -> dict[str, Any]:
        """UC-03: Return merged parameters once every conflict has a chosen value."""
        inherited, conflicts = self.preview_merge(parent_ids)
        unresolved: list[str] = []
        for key, options in conflicts.items():
            candidates = dict(options)
            selected_parent = selections.get(key)
            if selected_parent is None or selected_parent not in candidates:
                unresolved.append(key)
            else:
                inherited[key] = candidates[selected_parent]
        if unresolved:
            raise UnresolvedMergeConflictError(unresolved)
        return inherited

    # Part E
    def ancestors(self, node_id: str) -> list[ExperimentNode]:
        """UC-05: Return the ancestors of a node, nearest first, each once."""
        seen = {node_id}
        result: list[ExperimentNode] = []
        level = [self.get(node_id)]
        while level:
            next_level: list[ExperimentNode] = []
            for current in level:
                for related_id in current.parent_ids:
                    if related_id not in seen:
                        seen.add(related_id)
                        related = self.get(related_id)
                        result.append(related)
                        next_level.append(related)
            level = next_level
        return result

    # Part E
    def descendants(self, node_id: str) -> list[ExperimentNode]:
        """UC-05: Return the descendants of a node, nearest first, each once."""
        seen = {node_id}
        result: list[ExperimentNode] = []
        level = [self.get(node_id)]
        while level:
            next_level: list[ExperimentNode] = []
            for current in level:
                for related_id in current.child_ids:
                    if related_id not in seen:
                        seen.add(related_id)
                        related = self.get(related_id)
                        result.append(related)
                        next_level.append(related)
            level = next_level
        return result
