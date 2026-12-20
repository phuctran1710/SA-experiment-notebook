"""Experiment Notebook page: joins the panels (docs/UI_LAYOUT.md).

Run with:  python -m src.ui.app
No business rules here. app.py only places the panels, keeps the shared UiState,
and redraws every panel after a change or a new selection.
"""
from __future__ import annotations

import importlib
from types import ModuleType
from typing import Callable

from nicegui import ui

from src.domain import NotebookService
from .state import UiState

# One service for the app: one user, one open project at a time (F6, F9).
service = NotebookService()


def load_panel(name: str) -> ModuleType | None:
    """Import src/ui/<name>.py, or return None while that panel is not merged yet."""
    module_name = f"{__package__}.{name}"
    try:
        return importlib.import_module(module_name)
    except ModuleNotFoundError as error:
        if error.name == module_name:
            return None
        raise  # the panel exists but one of its own imports is broken: show the real error


def place_panel(name: str, label: str, state: UiState, redraws: list[Callable[[], None]]) -> None:
    """Draw one panel in the current container, or a placeholder if it is not merged yet."""
    module = load_panel(name)
    if module is None:
        ui.label(f"{label}: panel not merged yet ({name}.py)").classes("text-grey italic")
        return
    redraws.append(module.build(service, state))


def header_text(state: UiState) -> tuple[str, str]:
    """Project name and summary for the header. Reads the service only; changes nothing."""
    try:
        graph = service.current_graph()
    except Exception:
        return "no project open", "Create or open a project"
    nodes = graph.all_nodes()
    roots = graph.roots()
    baseline = f"baseline {roots[0].node_id}" if roots else "no baseline yet"
    parts = [f"{len(nodes)} nodes", baseline]
    report = getattr(state, "report", None)  # set by panel A after create/open
    if report is not None:
        parts.append(f"{len(report.skipped_files)} skipped")
    return graph.project_name, " · ".join(parts)


@ui.page("/")
def page() -> None:
    state = UiState()
    redraws: list[Callable[[], None]] = []

    def redraw_all() -> None:
        project, summary = header_text(state)
        project_label.text = f"Project: {project}"
        summary_label.text = summary
        for redraw in redraws:
            try:
                redraw()
            except Exception as error:  # a broken panel must not stop the others
                ui.notify(f"Redraw failed: {type(error).__name__}: {error}", type="negative")

    def select(node_id: str | None) -> None:
        state.selected_id = node_id
        redraw_all()

    state.select = select
    state.refresh = redraw_all

    with ui.header().classes("items-center gap-6 bg-slate-800"):
        ui.label("Experiment Notebook").classes("text-lg font-bold")
        project_label = ui.label()
        summary_label = ui.label().classes("opacity-80")

    with ui.row().classes("w-full no-wrap items-start gap-4"):
        with ui.column().classes("gap-2").style("width: 280px; min-width: 280px"):
            place_panel("panel_a", "A Projects", state, redraws)

        with ui.column().classes("gap-2 grow min-w-0"):
            place_panel("panel_e", "E Graph and lineage", state, redraws)

        with ui.column().classes("gap-2").style("width: 420px; min-width: 420px"):
            with ui.tabs().classes("w-full") as tabs:
                tab_experiment = ui.tab("Experiment")
                tab_merge = ui.tab("Merge")
                tab_run = ui.tab("Run & Search")
            with ui.tab_panels(tabs, value=tab_experiment).classes("w-full"):
                with ui.tab_panel(tab_experiment):
                    place_panel("panel_b", "B Experiment", state, redraws)
                with ui.tab_panel(tab_merge):
                    place_panel("panel_c", "C Merge", state, redraws)
                with ui.tab_panel(tab_run):
                    place_panel("panel_d", "D Run and search", state, redraws)

    redraw_all()


if __name__ in {"__main__", "__mp_main__"}:
    ui.run(title="Experiment Notebook", port=8080, reload=False)
