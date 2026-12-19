"""Experiment state, load reporting, and lineage results."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import StrEnum
from math import isfinite
from typing import Any

from .errors import InvalidMetricError, InvalidStateTransitionError, MissingMetricError, ParametersLockedError


class NodeStatus(StrEnum):
    """UC-02/UC-04: Lifecycle states used in storage and the interface."""

    PLANNED = "PLANNED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    ABANDONED = "ABANDONED"


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _finite_number(value: object) -> bool:
    if isinstance(value, bool):
        return False
    if isinstance(value, int):
        return True
    return isinstance(value, float) and isfinite(value)


def _valid_value(value: Any, depth: int = 0) -> bool:
    if depth > 32:
        return False
    if value is None or isinstance(value, (str, bool)) or _finite_number(value):
        return True
    if isinstance(value, list):
        return all(_valid_value(item, depth + 1) for item in value)
    if isinstance(value, dict):
        return all(isinstance(key, str) and _valid_value(item, depth + 1) for key, item in value.items())
    return False


@dataclass
class ExperimentNode:
    """UC-02/UC-04: Own experiment data and enforce lifecycle transitions."""

    node_id: str
    title: str
    status: NodeStatus = NodeStatus.PLANNED
    created_at: datetime = field(default_factory=_now)
    executed_at: datetime | None = None
    author: str = ""
    code_file: str = ""
    equation: str = ""
    expected_outcome: str = ""
    parent_ids: list[str] = field(default_factory=list)
    child_ids: list[str] = field(default_factory=list)
    parameters: dict[str, Any] = field(default_factory=dict)
    results: dict[str, float] = field(default_factory=dict)
    notes: str = ""

    def branch_child(
        self, node_id: str, title: str, overrides: dict[str, Any], author: str,
        code_file: str, equation: str, expected_outcome: str, notes: str,
    ) -> ExperimentNode:
        """UC-02: Create an independent planned child."""
        return ExperimentNode(
            node_id=node_id, title=title, author=author, code_file=code_file,
            equation=equation, expected_outcome=expected_outcome, notes=notes,
            parent_ids=[self.node_id], parameters=deepcopy(self.parameters | overrides),
        )

    def update_parameters(self, parameters: dict[str, Any]) -> None:
        """UC-02: Replace parameters unless the experiment is completed."""
        if self.status == NodeStatus.COMPLETED:
            raise ParametersLockedError("Completed parameters are locked. Branch the experiment to change them.")
        self.parameters = deepcopy(parameters)

    def start(self) -> None:
        """UC-04: Start a planned experiment."""
        self._require_state("start", NodeStatus.PLANNED)
        self.status = NodeStatus.IN_PROGRESS

    def record_metric(self, name: str, value: float) -> None:
        """UC-04: Create or replace a numeric metric on a running experiment."""
        self._require_state("record a metric", NodeStatus.IN_PROGRESS)
        if not isinstance(name, str) or not name.strip() or not _finite_number(value):
            raise InvalidMetricError("Enter a metric name and a finite numeric value.")
        self.results[name.strip()] = value

    def complete(self) -> None:
        """UC-04: Complete a running experiment that has results."""
        self._require_state("complete", NodeStatus.IN_PROGRESS)
        if not self.results:
            raise MissingMetricError("Record at least one metric before completing the experiment.")
        self.status = NodeStatus.COMPLETED
        self.executed_at = _now()

    def abandon(self) -> None:
        """UC-04: Abandon a planned or running experiment."""
        self._require_state("abandon", NodeStatus.PLANNED, NodeStatus.IN_PROGRESS)
        self.status = NodeStatus.ABANDONED

    def _require_state(self, action: str, *allowed: NodeStatus) -> None:
        if self.status not in allowed:
            raise InvalidStateTransitionError(f"Cannot {action} {self.node_id} while it is {self.status.value}.")


@dataclass
class LoadReport:
    """UC-01: Describe loaded experiments and recoverable import issues."""

    loaded: list[str] = field(default_factory=list)
    skipped_files: list[tuple[str, str]] = field(default_factory=list)
    reserved_ids: list[str] = field(default_factory=list)
    removed_links: list[tuple[str, str]] = field(default_factory=list)
    roots: list[str] = field(default_factory=list)

    def is_clean(self) -> bool:
        """UC-01: Identify loads with no skipped file or removed edge."""
        return not (self.skipped_files or self.removed_links)


@dataclass(frozen=True)
class Lineage:
    """UC-05: Describe the selection and its reachable nodes."""

    node_id: str
    ancestor_ids: list[str]
    descendant_ids: list[str]
