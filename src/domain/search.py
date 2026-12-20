"""GraphSearchEngine (design/04_class_diagram.puml)."""
from __future__ import annotations

import math

from .errors import InvalidSearchCriteriaError
from .graph import ExperimentGraph
from .node import ExperimentNode, NodeStatus


class GraphSearchEngine:
    # Part D
    @staticmethod
    def search(graph: ExperimentGraph, status: NodeStatus | None = None, parameter_name: str | None = None, parameter_min: float | None = None, parameter_max: float | None = None, metric_name: str | None = None, threshold: float | None = None, keyword: str | None = None) -> list[ExperimentNode]:
        """UC-06: Return nodes that match every active search criterion."""
        if status is not None and not isinstance(status, NodeStatus):
            raise InvalidSearchCriteriaError("Status must be a NodeStatus")
        for name in (parameter_name, metric_name, keyword):
            if name is not None and not isinstance(name, str):
                raise InvalidSearchCriteriaError("Names and keyword must be text")
        parameter_name = parameter_name.strip() if parameter_name else None
        metric_name = metric_name.strip() if metric_name else None
        keyword = keyword.strip().casefold() if keyword else None
        has_bounds = parameter_min is not None or parameter_max is not None
        if bool(parameter_name) != has_bounds:
            raise InvalidSearchCriteriaError("A parameter filter needs a name and at least one bound")
        if bool(metric_name) != (threshold is not None):
            raise InvalidSearchCriteriaError("A metric filter needs a name and threshold")
        for value in (parameter_min, parameter_max, threshold):
            if value is not None and not _is_finite_number(value):
                raise InvalidSearchCriteriaError("Bounds and threshold must be finite numbers")
        if parameter_min is not None and parameter_max is not None and parameter_min > parameter_max:
            raise InvalidSearchCriteriaError("Parameter minimum exceeds maximum")
        if status is None and not parameter_name and not metric_name and not keyword:
            raise InvalidSearchCriteriaError("At least one search criterion is required")

        matches = []
        for node in graph.all_nodes():
            if status is not None and node.status is not status:
                continue
            if parameter_name:
                value = node.parameters.get(parameter_name)
                if not _is_finite_number(value):
                    continue
                if parameter_min is not None and value < parameter_min:
                    continue
                if parameter_max is not None and value > parameter_max:
                    continue
            if metric_name:
                value = node.results.get(metric_name)
                if not _is_finite_number(value) or value < threshold:
                    continue
            if keyword and keyword not in node.notes.casefold():
                continue
            matches.append(node)
        return matches


def _is_finite_number(value: object) -> bool:
    return type(value) is int or (isinstance(value, float) and math.isfinite(value))
