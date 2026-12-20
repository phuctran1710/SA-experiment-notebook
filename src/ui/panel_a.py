"""Panel A: projects (UC-01). Only calls NotebookService; no business rules, no file access."""
from __future__ import annotations

from pathlib import Path
from typing import Callable

from nicegui import ui

from src.domain import LoadReport, NotebookService
from .state import UiState


def build(service: NotebookService, state: UiState) -> Callable[[], None]:
    """Draw the projects panel and return its redraw function."""
    last_report: dict[str, LoadReport | None] = {"value": None}

    def show_error(error: Exception) -> None:
        ui.notify(f"{type(error).__name__}: {error}", type="negative")

    def after_success(report: LoadReport, message: str) -> None:
        last_report["value"] = report
        state.report = report
        state.report = report
        ui.notify(message, type="positive")
        state.select(None)
        state.refresh()

    def create_project() -> None:
        try:
            report = service.create_project(Path(parent_input.value), name_input.value)
        except Exception as error:
            show_error(error)
            return
        after_success(report, f"Project {name_input.value.strip()} created")

    def open_project() -> None:
        try:
            report = service.open_project(Path(open_input.value))
            name = service.current_graph().project_name
        except Exception as error:
            show_error(error)
            return
        after_success(report, f"Project {name} opened")

    with ui.column().classes("w-full gap-2"):
        ui.label("Projects").classes("text-lg font-bold")

        ui.label("New project").classes("font-bold")
        parent_input = ui.input("Parent folder", value="sample_projects").classes("w-full")
        name_input = ui.input("Project name").classes("w-full")
        ui.button("Create project", on_click=create_project)

        ui.separator()
        ui.label("Open project").classes("font-bold")
        open_input = ui.input("Project folder", value="sample_projects/image-classification").classes("w-full")
        ui.button("Open project", on_click=open_project)

        ui.separator()
        ui.label("Load report").classes("font-bold")
        report_box = ui.column().classes("w-full gap-1")

    def redraw() -> None:
        report_box.clear()
        report = last_report["value"]
        with report_box:
            if report is None:
                ui.label("Create or open a project").classes("text-grey")
                return
            baseline = ", ".join(report.roots) if report.roots else "none yet"
            ui.label(f"{len(report.loaded)} loaded, baseline {baseline}, {len(report.skipped_files)} skipped")
            for file_name, reason in report.skipped_files:
                ui.label(f"{file_name} was skipped: {reason}").classes("text-negative")
            for child_id, parent_id in report.removed_links:
                ui.label(f"Link removed: {child_id} pointed to missing {parent_id}").classes("text-warning")

    redraw()
    return redraw
