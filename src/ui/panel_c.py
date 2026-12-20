"""Panel C: merge experiments (UC-03). Only calls NotebookService."""
from __future__ import annotations

from typing import Callable

from nicegui import ui

from src.domain import NotebookService, NoOpenProjectError, StaleMergePreviewError
from .state import UiState


def build(service: NotebookService, state: UiState) -> Callable[[], None]:
    """Draw the merge panel and return its redraw function."""
    last_graph = None

    def show_error(error: Exception) -> None:
        ui.notify(f"{type(error).__name__}: {error}", type="negative")

    def confirm(revision: int, parent_ids: list[str], choices: dict[str, ui.select]) -> None:
        selections = {key: field.value for key, field in choices.items() if field.value is not None}
        try:
            node = service.merge_experiments(revision, parent_ids, title_input.value, selections)
        except StaleMergePreviewError as error:
            preview_box.clear()
            show_error(error)
            return
        except Exception as error:
            show_error(error)
            return

        preview_box.clear()
        title_input.value = ""
        parent_select.set_value([])
        ui.notify(f"{node.node_id} saved as {node.status.value}", type="positive")
        state.refresh()

    def preview() -> None:
        parent_ids = list(parent_select.value or [])
        try:
            revision, inherited, conflicts = service.preview_merge(parent_ids)
        except Exception as error:
            show_error(error)
            return

        preview_box.clear()
        choices: dict[str, ui.select] = {}
        with preview_box:
            ui.label("Inherited parameters").classes("font-bold")
            if not inherited:
                ui.label("No inherited parameters").classes("text-grey")
            for key, value in inherited.items():
                ui.label(f"{key} = {value!r}")

            if conflicts:
                ui.label("Resolve parameter conflicts").classes("font-bold")
            for key, candidates in conflicts.items():
                options = {parent_id: f"{value!r} ({parent_id})" for parent_id, value in candidates}
                choices[key] = ui.select(options, label=key).classes("w-full")

            ui.button("Confirm", on_click=lambda: confirm(revision, parent_ids, choices))

    with ui.column().classes("w-full gap-2"):
        ui.label("Merge experiments").classes("text-lg font-bold")
        empty_hint = ui.label("").classes("text-grey")
        with ui.column().classes("w-full gap-2") as form:
            ui.label("Choose at least two COMPLETED experiments as parents.").classes("text-grey text-sm")
            parent_select = ui.select(
                {}, label="Parent experiments", multiple=True,
            ).classes("w-full").props("use-chips")
            title_input = ui.input("Title").classes("w-full")
            ui.button("Preview", on_click=preview)
            preview_box = ui.column().classes("w-full gap-1")
            parent_select.on_value_change(lambda: preview_box.clear())

    def redraw() -> None:
        nonlocal last_graph
        try:
            graph = service.current_graph()
            options = {
                node.node_id: f"{node.node_id} · {node.title} · {node.status.value}"
                for node in graph.all_nodes()
            }
        except NoOpenProjectError:
            graph, options = None, {}
        except Exception as error:
            show_error(error)
            return

        preview_box.clear()
        if graph is not last_graph:
            title_input.value = ""
        last_graph = graph
        default_parents = [state.selected_id] if state.selected_id in options else []
        parent_select.set_options(options, value=default_parents)
        empty_hint.text = "Create or open a project" if graph is None else "No experiments yet"
        empty_hint.set_visibility(not options)
        form.set_visibility(bool(options))

    redraw()
    return redraw
