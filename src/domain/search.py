"""GraphSearchEngine (design/04_class_diagram.puml)."""
from __future__ import annotations

from .graph import ExperimentGraph
from .node import ExperimentNode, NodeStatus


class GraphSearchEngine:
    # Part D
    @staticmethod
    def search(graph: ExperimentGraph, status: NodeStatus | None = None, parameter_name: str | None = None, parameter_min: float | None = None, parameter_max: float | None = None, metric_name: str | None = None, threshold: float | None = None, keyword: str | None = None) -> list[ExperimentNode]:
        """UC-06: Return nodes that match every active search criterion."""
        raise NotImplementedError
