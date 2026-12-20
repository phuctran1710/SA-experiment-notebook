"""ExperimentNode and NodeStatus (design/04_class_diagram.puml)."""
from __future__ import annotations

import copy
import math
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

from .errors import (
    InvalidMetricError,
    InvalidStateTransitionError,
    MissingMetricError,
    ParametersLockedError,
)


class NodeStatus(Enum):
    PLANNED = "PLANNED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    ABANDONED = "ABANDONED"


@dataclass
class ExperimentNode:
    node_id: str
    title: str
    status: NodeStatus = NodeStatus.PLANNED
    created_at: datetime = field(default_factory=datetime.now)
    executed_at: datetime | None = None
    author: str = ""
    code_file: str = ""
    equation: str = ""
    expected_outcome: str = ""
    parent_ids: list[str] = field(default_factory=list)
    child_ids: list[str] = field(default_factory=list)  # calculated, not saved
    parameters: dict[str, Any] = field(default_factory=dict)
    results: dict[str, float] = field(default_factory=dict)
    notes: str = ""

    # Part B
    def branch_child(self, node_id: str, title: str, overrides: dict[str, Any], author: str, code_file: str, equation: str, expected_outcome: str, notes: str) -> ExperimentNode:
        """UC-02: Branch one experiment into a new PLANNED child."""
        child_parameters = copy.deepcopy(self.parameters)
        child_parameters.update(copy.deepcopy(overrides))
        return ExperimentNode(
            node_id=node_id, title=title, status=NodeStatus.PLANNED, created_at=datetime.now(),
            executed_at=None, author=author, code_file=code_file, equation=equation,
            expected_outcome=expected_outcome, parent_ids=[self.node_id], child_ids=[],
            parameters=child_parameters, results={}, notes=notes,
        )

    # Part B
    def update_parameters(self, parameters: dict[str, Any]) -> None:
        """UC-02: Replace the parameters of an experiment that is not final."""
        if self.status in (NodeStatus.COMPLETED, NodeStatus.ABANDONED):
            raise ParametersLockedError(f"{self.node_id} is {self.status.value}; branch a new experiment instead")
        self.parameters = copy.deepcopy(parameters)

    # Part D
    def start(self) -> None:
        """UC-04: Move a PLANNED experiment to IN_PROGRESS."""
        if self.status is not NodeStatus.PLANNED:
            raise InvalidStateTransitionError("Only a PLANNED experiment can start")
        self.status = NodeStatus.IN_PROGRESS

    # Part D
    def record_metric(self, name: str, value: float) -> None:
        """UC-04: Record or update a numeric metric on an IN_PROGRESS experiment."""
        if self.status is not NodeStatus.IN_PROGRESS:
            raise InvalidStateTransitionError("Metrics require an IN_PROGRESS experiment")
        if not isinstance(name, str) or not name.strip():
            raise InvalidMetricError("Metric name must not be blank")
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise InvalidMetricError("Metric value must be numeric")
        if isinstance(value, float) and not math.isfinite(value):
            raise InvalidMetricError("Metric value must be finite")
        self.results[name] = value

    # Part D
    def complete(self) -> None:
        """UC-04: Complete an IN_PROGRESS experiment that has at least one metric."""
        if self.status is not NodeStatus.IN_PROGRESS:
            raise InvalidStateTransitionError("Only an IN_PROGRESS experiment can complete")
        if not self.results:
            raise MissingMetricError("Completion requires at least one metric")
        self.executed_at = datetime.now()
        self.status = NodeStatus.COMPLETED

    # Part D
    def abandon(self) -> None:
        """UC-04: Abandon a PLANNED or IN_PROGRESS experiment."""
        if self.status not in (NodeStatus.PLANNED, NodeStatus.IN_PROGRESS):
            raise InvalidStateTransitionError("Only a non-final experiment can be abandoned")
        self.status = NodeStatus.ABANDONED
