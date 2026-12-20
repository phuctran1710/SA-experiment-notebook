"""Panel D: run experiments (UC-04) and search (UC-06)."""
from __future__ import annotations

from typing import Callable

from nicegui import ui

from src.domain import ExperimentNode, NotebookService, NodeStatus
from .state import UiState


_STATUS_COLORS = {
    NodeStatus.COMPLETED: "#1d8a4c",
    NodeStatus.IN_PROGRESS: "#2f6fd6",
    NodeStatus.PLANNED: "#8a94ad",
    NodeStatus.ABANDONED: "#c0284a",
}


def build(service: NotebookService, state: UiState) -> Callable[[], None]:
    """Draw the Run and Search tabs and return their redraw function."""

    def show_error(error: Exception) -> None:
        ui.notify(f"{type(error).__name__}: {error}", type="negative")

    def run_action(operation: Callable[[], ExperimentNode], message: Callable[[ExperimentNode], str] | None = None) -> None:
        try:
            node = operation()
        except Exception as error:
            show_error(error)
            return
        text = message(node) if message else f"{node.node_id} saved as {node.status.value}"
        ui.notify(text, type="positive")
        state.refresh()

    def redraw_search(announce_errors: bool = False) -> bool:
        """Redraw the result list. Only a Search click (announce_errors=True) shows an error toast,
        so invalid filters left in the form do not pop up again when another panel redraws."""
        criteria = {
            "status": status_filter.value,
            "parameter_name": (parameter_name.value or "").strip() or None,
            "parameter_min": parameter_min.value,
            "parameter_max": parameter_max.value,
            "metric_name": (metric_name.value or "").strip() or None,
            "threshold": threshold.value,
            "keyword": (keyword.value or "").strip() or None,
        }
        try:
            graph = service.current_graph()
            if any(value is not None for value in criteria.values()):
                nodes = service.search_experiments(**criteria)
            else:
                nodes = graph.all_nodes()
            has_nodes = bool(graph.all_nodes())
        except Exception as error:
            results_box.clear()
            if announce_errors:
                show_error(error)
            with results_box:
                ui.label(f"Search could not be completed ({type(error).__name__}: {error})").classes("text-negative")
            return False

        results_box.clear()
        with results_box:
            if not nodes:
                ui.label("No matching experiments" if has_nodes else "No experiments yet").classes("text-grey")
            for node in nodes:
                with ui.row().classes("w-full items-center justify-between gap-2"):
                    ui.button(
                        f"{node.node_id} - {node.title}",
                        on_click=lambda node_id=node.node_id: state.select(node_id),
                    ).props("flat no-caps").classes("text-left")
                    ui.label(node.status.value).style(f"color: {_STATUS_COLORS[node.status]}")
        return True

    def search() -> None:
        if redraw_search(announce_errors=True):
            ui.notify("Search results updated", type="positive")
            state.refresh()

    def clear_filters() -> None:
        for field in (status_filter, parameter_min, parameter_max, threshold):
            field.set_value(None)
        for field in (parameter_name, metric_name, keyword):
            field.set_value("")
        search()

    with ui.column().classes("w-full gap-2"):
        with ui.tabs().classes("w-full") as tabs:
            run_tab = ui.tab("Run")
            search_tab = ui.tab("Search")
        with ui.tab_panels(tabs, value=run_tab).classes("w-full"):
            with ui.tab_panel(run_tab).classes("w-full p-0"):
                selected_box = ui.column().classes("w-full gap-1")
                with ui.column().classes("w-full gap-2") as actions:
                    ui.button(
                        "Start",
                        on_click=lambda: run_action(lambda: service.start_experiment(state.selected_id)),
                    )
                    metric_input = ui.input("Metric name").classes("w-full")
                    metric_value = ui.number("Metric value", value=None).props("clearable").classes("w-full")
                    ui.button(
                        "Record metric",
                        on_click=lambda: run_action(
                            lambda: service.record_metric(state.selected_id, metric_input.value, metric_value.value),
                            message=lambda node: f"{(metric_input.value or '').strip()} = {metric_value.value} recorded on {node.node_id}",
                        ),
                    )
                    with ui.row().classes("gap-2"):
                        ui.button(
                            "Complete",
                            on_click=lambda: run_action(lambda: service.complete_experiment(state.selected_id)),
                        )
                        ui.button(
                            "Abandon",
                            on_click=lambda: run_action(lambda: service.abandon_experiment(state.selected_id)),
                        ).props("outline")
            with ui.tab_panel(search_tab).classes("w-full p-0"):
                status_filter = ui.select(
                    {status: status.value for status in NodeStatus}, label="Status",
                ).props("clearable").classes("w-full")
                parameter_name = ui.input("Parameter name").classes("w-full")
                with ui.row().classes("w-full gap-2"):
                    parameter_min = ui.number("Parameter minimum", value=None).props("clearable").classes("flex-1 w-0")
                    parameter_max = ui.number("Parameter maximum", value=None).props("clearable").classes("flex-1 w-0")
                metric_name = ui.input("Metric name").classes("w-full")
                threshold = ui.number("Metric threshold", value=None).props("clearable").classes("w-full")
                keyword = ui.input("Notes keyword").classes("w-full")
                with ui.row().classes("gap-2"):
                    ui.button("Search", on_click=search)
                    ui.button("Clear filters", on_click=clear_filters).props("flat")
                results_box = ui.column().classes("w-full gap-2")

    def redraw() -> None:
        selected_box.clear()
        try:
            graph = service.current_graph()
        except Exception:
            # No project open is a normal state at start-up: show the empty message, not an error toast.
            actions.set_visibility(False)
            results_box.clear()
            with selected_box:
                ui.label("Create or open a project").classes("text-grey")
            with results_box:
                ui.label("Create or open a project").classes("text-grey")
            return

        try:
            node = graph.get(state.selected_id) if state.selected_id else None
        except Exception as error:
            show_error(error)
            actions.set_visibility(False)
            with selected_box:
                ui.label("Selected experiment unavailable").classes("text-negative")
            redraw_search()
            return

        actions.set_visibility(node is not None)
        with selected_box:
            if node is None:
                ui.label("Select an experiment" if graph.all_nodes() else "No experiments yet").classes("text-grey")
            else:
                ui.label(f"{node.node_id} - {node.title}").classes("font-bold")
                ui.label(node.status.value).style(f"color: {_STATUS_COLORS[node.status]}")
                if node.executed_at is not None:
                    ui.label(f"Executed at {node.executed_at.isoformat(sep=' ', timespec='seconds')}")
                for name, value in node.results.items():
                    ui.label(f"{name} = {value}")
        redraw_search()

    redraw()
    return redraw
