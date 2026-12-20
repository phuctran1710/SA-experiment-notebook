"""Panel E: graph view and lineage (UC-05). Only calls NotebookService; no business rules, no file access."""
from __future__ import annotations

import re
from typing import Callable

from nicegui import ui

from src.domain import NoOpenProjectError, NotebookService
from .state import UiState

STATUS_COLORS = {
    "COMPLETED": "#1d8a4c",
    "IN_PROGRESS": "#2f6fd6",
    "PLANNED": "#8a94ad",
    "ABANDONED": "#c0284a",
}
SELECTED_COLOR = "#e0115f"
DIM_OPACITY = 0.35
_UNSAFE = set('"#&;<>[](){}|\\`\'')


def _label_text(text: str) -> str:
    """Make free text safe inside a quoted Mermaid label."""
    text = " ".join(str(text).split())
    return "".join(f"#{ord(ch)};" if ch in _UNSAFE else ch for ch in text)


def _safe_id(node_id: str) -> str:
    return re.sub(r"\W", "_", node_id)


def _status_name(node) -> str:
    return getattr(node.status, "value", str(node.status))


def _status_class(node) -> str:
    return "st_" + _status_name(node).lower()   # display class only


def build(service: NotebookService, state: UiState) -> Callable[[], None]:
    """Draw the graph and lineage panel and return its redraw function."""
    ui.add_css(".panel-e-graph svg { width: 100% !important; max-width: none !important; height: auto; min-height: 220px; }")
    safe_to_real: dict[str, str] = {}
    guard = {"updating": False}

    def show_error(error: Exception) -> None:
        ui.notify(f"{type(error).__name__}: {error}", type="negative")

    def pick(node_id: str | None) -> None:
        try:
            state.select(node_id)
        except Exception as error:
            show_error(error)

    def on_graph_click(event) -> None:
        pick(safe_to_real.get(event.node_id, event.node_id))

    def on_dropdown(event) -> None:
        if guard["updating"] or event.value == state.selected_id:
            return
        pick(event.value)

    def mermaid_source(nodes, highlight: set[str], selected: str | None) -> str:
        lines = ["flowchart LR"]
        for status, color in STATUS_COLORS.items():
            lines.append(f"classDef st_{status.lower()} fill:{color},stroke:{color},color:#ffffff")
        for status, color in STATUS_COLORS.items():
            base = f"fill:{color},stroke:{color},color:#ffffff"
            lines.append(f"classDef st_{status.lower()}_sel fill:{color},color:#ffffff,stroke:{SELECTED_COLOR},stroke-width:4px")
            lines.append(f"classDef st_{status.lower()}_dim {base},opacity:{DIM_OPACITY}")
        for node in nodes:
            lines.append(f'{_safe_id(node.node_id)}["{_label_text(node.node_id)}<br/>{_label_text(node.title)}"]')
        for node in nodes:
            for parent_id in node.parent_ids:
                lines.append(f"{_safe_id(parent_id)} --> {_safe_id(node.node_id)}")
        for node in nodes:
            css = _status_class(node)   # one class per node: status color, plus _sel or _dim variant
            if selected is not None:
                if node.node_id == selected:
                    css += "_sel"
                elif node.node_id not in highlight:
                    css += "_dim"
            lines.append(f"class {_safe_id(node.node_id)} {css}")
        return "\n".join(lines)

    def node_card(graph, node_id: str) -> None:
        node = graph.get(node_id)
        color = STATUS_COLORS.get(_status_name(node), "#8a94ad")
        with ui.card().classes("w-full gap-0 p-2"):
            with ui.row().classes("items-center gap-2"):
                ui.label(f"{node.node_id}  {node.title}").classes("font-bold")
                ui.badge(_status_name(node), color=color)
            params = ", ".join(f"{k}={v}" for k, v in node.parameters.items()) or "none"
            results = ", ".join(f"{k}={v}" for k, v in node.results.items()) or "none"
            ui.label(f"Parameters: {params}").classes("text-sm")
            ui.label(f"Results: {results}").classes("text-sm")

    with ui.column().classes("w-full gap-2"):
        ui.label("Experiment graph").classes("text-lg font-bold")
        graph_box = ui.column().classes("w-full gap-1")
        with ui.row().classes("w-full items-center gap-2"):
            picker = ui.select([], label="Select node", on_change=on_dropdown, clearable=False).classes("w-48")
            ui.button("Clear selection", on_click=lambda: pick(None))
        ui.separator()
        lineage_box = ui.column().classes("w-full gap-2")

    def redraw() -> None:
        graph_box.clear()
        lineage_box.clear()
        safe_to_real.clear()
        try:
            graph = service.current_graph()
            nodes = graph.all_nodes()
        except NoOpenProjectError:
            _set_picker([], None)
            with graph_box:
                ui.label("Create or open a project").classes("text-grey")
            return
        except Exception as error:
            show_error(error)
            return
        if not nodes:
            _set_picker([], None)
            with graph_box:
                ui.label("No experiments yet").classes("text-grey")
            return

        selected = state.selected_id
        lineage = None
        if selected is not None:
            try:
                lineage = service.get_lineage(selected)
            except Exception as error:
                show_error(error)
                selected = None
        highlight = set(lineage.ancestor_ids) | set(lineage.descendant_ids) if lineage else set()
        for node in nodes:
            safe_to_real[_safe_id(node.node_id)] = node.node_id

        _set_picker([n.node_id for n in nodes], selected)
        with graph_box:
            ui.mermaid(mermaid_source(nodes, highlight, selected), on_node_click=on_graph_click).classes("w-full panel-e-graph")

        with lineage_box:
            if lineage is None:
                ui.label("Click a node or pick one from the list").classes("text-grey")
                return
            try:
                ui.label("Ancestors (nearest first)").classes("font-bold")
                if lineage.ancestor_ids:
                    for node_id in lineage.ancestor_ids:
                        node_card(graph, node_id)
                else:
                    ui.label(f"{lineage.node_id} is the baseline").classes("text-grey")
                ui.label("Descendants (nearest first)").classes("font-bold")
                if lineage.descendant_ids:
                    for node_id in lineage.descendant_ids:
                        node_card(graph, node_id)
                else:
                    ui.label("No descendants").classes("text-grey")
            except Exception as error:
                show_error(error)

    def _set_picker(ids: list[str], selected: str | None) -> None:
        guard["updating"] = True
        try:
            picker.set_options(ids, value=selected)
        finally:
            guard["updating"] = False

    redraw()
    return redraw
