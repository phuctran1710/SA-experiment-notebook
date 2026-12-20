"""Read-only experiment filters."""

from __future__ import annotations

from .errors import InvalidSearchCriteriaError
from .graph import ExperimentGraph
from .models import ExperimentNode, NodeStatus, _finite_number


class GraphSearchEngine:
    """UC-06: Apply all selected filters to experiments in one graph."""

    def search(
        self, graph: ExperimentGraph, status: NodeStatus | None = None,
        parameter_name: str | None = None, min_value: float | None = None,
        max_value: float | None = None, metric_name: str | None = None,
        threshold: float | None = None, keyword: str | None = None,
    ) -> list[ExperimentNode]:
        """UC-06: Search by lifecycle, numeric values, and case-folded notes."""
        if any(value is not None and not _finite_number(value) for value in (min_value, max_value, threshold)):
            raise InvalidSearchCriteriaError("Filter values must be finite numbers.")
        if min_value is not None and max_value is not None and min_value > max_value:
            raise InvalidSearchCriteriaError("Parameter minimum must be at most its maximum.")
        parameter_name = (parameter_name or "").strip()
        metric_name = (metric_name or "").strip()
        if (min_value is not None or max_value is not None) and not parameter_name:
            raise InvalidSearchCriteriaError("Enter a parameter name to use a numeric range.")
        if threshold is not None and not metric_name:
            raise InvalidSearchCriteriaError("Enter a metric name to use a threshold.")
        if status is not None:
            try:
                status = NodeStatus(status)
            except ValueError as exc:
                raise InvalidSearchCriteriaError("Choose a supported experiment status.") from exc
        notes_query = (keyword or "").strip().casefold()
        result = []
        for node in graph.all_nodes():
            if status is not None and node.status != status:
                continue
            if parameter_name and not _within(node.parameters.get(parameter_name), min_value, max_value):
                continue
            if metric_name and not _within(node.results.get(metric_name), threshold, None):
                continue
            if notes_query and notes_query not in node.notes.casefold():
                continue
            result.append(node)
        return result


def _within(value: object, minimum: float | None, maximum: float | None) -> bool:
    return (
        _finite_number(value)
        and (minimum is None or value >= minimum)
        and (maximum is None or value <= maximum)
    )
