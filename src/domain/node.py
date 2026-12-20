"""ExperimentNode and NodeStatus (design/04_class_diagram.puml)."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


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
        raise NotImplementedError

    # Part B
    def update_parameters(self, parameters: dict[str, Any]) -> None:
        """UC-02: Replace the parameters of an experiment that is not final."""
        raise NotImplementedError

    # Part D
    def start(self) -> None:
        """UC-04: Move a PLANNED experiment to IN_PROGRESS."""
        raise NotImplementedError

    # Part D
    def record_metric(self, name: str, value: float) -> None:
        """UC-04: Record or update a numeric metric on an IN_PROGRESS experiment."""
        raise NotImplementedError

    # Part D
    def complete(self) -> None:
        """UC-04: Complete an IN_PROGRESS experiment that has at least one metric."""
        raise NotImplementedError

    # Part D
    def abandon(self) -> None:
        """UC-04: Abandon a PLANNED or IN_PROGRESS experiment."""
        raise NotImplementedError
