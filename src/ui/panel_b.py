"""Panel B: record, branch and edit experiments (UC-02). Only calls NotebookService."""
from __future__ import annotations

from typing import Any, Callable

from nicegui import ui

from src.domain import NotebookService
from .state import UiState

RECORD, BRANCH, EDIT = "Record baseline", "Branch", "Edit parameters"


def parse_value(text: str) -> Any:
    """Turn what the researcher typed into a bool, int or float when it looks like one; else keep the text.
    This only reads the input. The service decides whether the value is accepted."""
    stripped = text.strip()
    if stripped.lower() in ("true", "false"):
        return stripped.lower() == "true"
    for convert in (int, float):
        try:
            return convert(stripped)
        except ValueError:
            continue
    return text


def build(service: NotebookService, state: UiState) -> Callable[[], None]:
    """Draw the experiment panel and return its redraw function."""
    rows: list[tuple[ui.input, ui.input]] = []

    def show_error(error: Exception) -> None:
        ui.notify(f"{type(error).__name__}: {error}", type="negative")

    def node_ids() -> list[str]:
        try:
            return [n.node_id for n in service.current_graph().all_nodes()]
        except Exception:
            return []

    def add_row(name: str = "", value: str = "") -> None:
        with rows_box:
            with ui.row().classes("w-full items-center gap-1") as row:
                name_input = ui.input("Name", value=name).classes("w-40")
                value_input = ui.input("Value", value=value).classes("w-32")
                pair = (name_input, value_input)
                rows.append(pair)

                def remove() -> None:
                    rows.remove(pair)
                    row.delete()

                ui.button(icon="close", on_click=remove).props("flat dense")

    def clear_rows() -> None:
        rows.clear()
        rows_box.clear()

    def collected_rows() -> list[tuple[str, Any]]:
        return [(name.value, parse_value(value.value)) for name, value in rows]

    def load_parent_values(node_id: str | None, only_names: bool) -> None:
        """Fill the rows from a node: names only (branch) or names with values (edit)."""
        clear_rows()
        if not node_id:
            return
        try:
            node = service.current_graph().get(node_id)
        except Exception:
            return
        for name, value in node.parameters.items():
            add_row(name, "" if only_names else str(value))

    def on_mode_change() -> None:
        is_branch, is_edit = mode.value == BRANCH, mode.value == EDIT
        parent_select.set_visibility(is_branch or is_edit)
        parent_select.props(f'label="{"Experiment to edit" if is_edit else "Parent experiment"}"')
        metadata_box.set_visibility(mode.value != EDIT)
        rows_label.text = ("Parameters (replace all)" if is_edit
                           else "Parameters to change (others are inherited)" if is_branch else "Parameters")
        inherit_select.set_visibility(is_branch)
        redraw_target()
        update_inherit_options()

    def redraw_target() -> None:
        if mode.value == EDIT:
            load_parent_values(parent_select.value, only_names=False)
        elif mode.value == BRANCH:
            clear_rows()

    def inherited_hint() -> None:
        if mode.value != BRANCH or not parent_select.value:
            hint.text = ""
            return
        try:
            parent = service.current_graph().get(parent_select.value)
        except Exception:
            hint.text = ""
            return
        hint.text = "Parent parameters: " + ", ".join(f"{k}={v}" for k, v in parent.parameters.items())

    def update_inherit_options() -> None:
        names: list[str] = []
        if mode.value == BRANCH and parent_select.value:
            try:
                names = list(service.current_graph().get(parent_select.value).parameters)
            except Exception:
                names = []
        inherit_select.set_options(names, value=None)

    def on_parent_change() -> None:
        inherited_hint()
        redraw_target()
        update_inherit_options()

    def add_from_parent(name: str | None) -> None:
        if not name:
            return
        value = service.current_graph().get(parent_select.value).parameters.get(name, "")
        add_row(name, str(value))
        inherit_select.set_value(None)

    def fields() -> dict[str, str]:
        return dict(
            title=title_input.value, author=author_input.value, code_file=code_input.value,
            equation=equation_input.value, expected_outcome=expected_input.value, notes=notes_input.value,
        )

    def reset_form() -> None:
        for field in (title_input, author_input, code_input, equation_input, expected_input, notes_input):
            field.value = ""
        clear_rows()

    def submit() -> None:
        try:
            if mode.value == RECORD:
                node = service.record_experiment(parameter_rows=collected_rows(), **fields())
                message = f"{node.node_id} saved as {node.status.value}"
            elif mode.value == BRANCH:
                node = service.branch_experiment(parent_select.value, override_rows=collected_rows(), **fields())
                message = f"{node.node_id} saved as {node.status.value}"
            else:
                node = service.update_experiment_parameters(parent_select.value, collected_rows())
                message = f"Parameters of {node.node_id} updated"
        except Exception as error:
            show_error(error)
            return
        ui.notify(message, type="positive")
        if mode.value != EDIT:
            reset_form()
            state.select(node.node_id)
        state.refresh()

    with ui.column().classes("w-full gap-2"):
        ui.label("Experiment").classes("text-lg font-bold")
        mode = ui.toggle([RECORD, BRANCH, EDIT], value=RECORD, on_change=lambda: on_mode_change())
        parent_select = ui.select([], label="Parent experiment", on_change=lambda: on_parent_change()).classes("w-full")
        hint = ui.label("").classes("text-grey text-sm")
        with ui.column().classes("w-full gap-1") as metadata_box:
            title_input = ui.input("Title").classes("w-full")
            author_input = ui.input("Author").classes("w-full")
            code_input = ui.input("Code file").classes("w-full")
            equation_input = ui.input("Equation").classes("w-full")
            expected_input = ui.input("Expected outcome").classes("w-full")
            notes_input = ui.textarea("Notes (Markdown, LaTeX like $x^2$)").classes("w-full")
            notes_preview = ui.markdown("", extras=["fenced-code-blocks", "tables", "latex"]).classes("w-full")
            notes_input.on_value_change(lambda e: notes_preview.set_content(e.value or ""))
        rows_label = ui.label("Parameters").classes("font-bold")
        inherit_select = ui.select([], label="Change a parent parameter",
                                   on_change=lambda e: add_from_parent(e.value)).classes("w-full")
        rows_box = ui.column().classes("w-full gap-0")
        with ui.row().classes("gap-2"):
            ui.button("Add parameter", on_click=lambda: add_row()).props("flat")
            ui.button("Save", on_click=submit)

    def redraw() -> None:
        ids = node_ids()
        parent_select.set_options(ids, value=state.selected_id if state.selected_id in ids else None)
        if not ids and mode.value != RECORD:
            mode.value = RECORD
        on_mode_change()
        inherited_hint()

    redraw()
    return redraw
