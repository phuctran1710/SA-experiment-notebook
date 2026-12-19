"""NiceGUI presentation of the notebook's six use cases."""

from __future__ import annotations

from html import escape
import json
from pathlib import Path
from typing import Any, Callable

from nicegui import ui

from src.domain.errors import StaleMergePreviewError
from src.domain.models import ExperimentNode, LoadReport, NodeStatus
from src.domain.service import NotebookService

STATUS_STYLE = {
    NodeStatus.PLANNED: ("Planned", "#e9efff", "#536ce1", "#203e98"),
    NodeStatus.IN_PROGRESS: ("In progress", "#fff2d6", "#c99435", "#6e460a"),
    NodeStatus.COMPLETED: ("Completed", "#dff7f0", "#45a996", "#145f54"),
    NodeStatus.ABANDONED: ("Abandoned", "#edf0f6", "#9aa5ba", "#515e74"),
}


def _display_value(value: Any) -> str:
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)


def _input_value(raw: str) -> Any:
    def reject_constant(value: str) -> Any:
        raise ValueError(value)

    try:
        return json.loads(raw, parse_constant=reject_constant)
    except ValueError:
        return raw


def _mermaid(nodes: list[ExperimentNode], selected: str | None, near: set[str]) -> str:
    lines = ["flowchart LR"]
    for node in nodes:
        title = escape(" ".join(node.title.split())[:36], quote=True)
        lines.append(f'  {node.node_id}["{node.node_id}<br/>{title}"]:::{node.status.value.lower()}')
        lines.append(f"  click {node.node_id} callback")
    for node in nodes:
        for parent_id in node.parent_ids:
            lines.append(f"  {parent_id} --> {node.node_id}")
    for status, (_, fill, border, ink) in STATUS_STYLE.items():
        lines.append(f"  classDef {status.value.lower()} fill:{fill},stroke:{border},color:{ink},stroke-width:1.4px")
    for node in nodes:
        if selected and node.node_id not in near:
            lines.append(f"  style {node.node_id} opacity:0.52")
        if node.node_id == selected:
            lines.append(f"  style {node.node_id} stroke:#304bd4,stroke-width:3px")
    return "\n".join(lines)


def _pill(status: NodeStatus) -> None:
    ui.label(STATUS_STYLE[status][0]).classes(f"pill {status.value.lower()}")


def _details(values: dict[str, Any], empty: str) -> None:
    if not values:
        ui.label(empty).classes("caption")
    for key, value in values.items():
        with ui.element("div").classes("detail-row"):
            ui.label(key).classes("detail-key")
            ui.label(_display_value(value)).classes("detail-value")


def _failure(error: Exception) -> None:
    ui.notify(str(error), type="negative", position="top-right", timeout=6500, close_button="Dismiss")


def _success(message: str) -> None:
    ui.notify(message, type="positive", position="top-right", timeout=3200)


def _parameter_editor(initial: dict[str, Any] | None = None) -> Callable[[], list[tuple[str, Any]]]:
    entries: list[tuple[Any, Any, Any]] = []
    rows = ui.column().classes("w-full gap-2")

    def add_row(key: str = "", value: str = "") -> None:
        with rows, ui.element("div").classes("parameter-row") as element:
            key_input = ui.input("Parameter", value=key).props("outlined dense")
            value_input = ui.input("Value", value=value).props("outlined dense")
            entry = key_input, value_input, element

            def remove_row() -> None:
                entries.remove(entry)
                element.delete()

            ui.button(icon="close", on_click=remove_row).props("flat dense").tooltip("Remove parameter")
            entries.append(entry)

    for key, value in (initial or {}).items():
        add_row(key, json.dumps(value, ensure_ascii=False) if isinstance(value, str) else _display_value(value))
    if not entries:
        add_row()
    ui.button("Add parameter", icon="add", on_click=add_row).props("flat dense no-caps color=primary")
    ui.label("Enter text, a number, or a JSON value.").classes("caption")

    def read_rows() -> list[tuple[str, Any]]:
        return [
            (name.value, _input_value(value.value))
            for name, value, _ in entries
            if name.value.strip() or value.value.strip()
        ]

    return read_rows


def run(workspace: Path, sample: Path, port: int = 8088) -> None:
    """Run the local preview website."""
    service = NotebookService()
    initial_report = service.open_project(sample)
    css = Path(__file__).with_name("theme.css").read_text(encoding="utf-8")

    @ui.page("/")
    def notebook_page() -> None:
        ui.colors(primary="#304bd4", secondary="#147060", positive="#0b7965", negative="#b52b42")
        ui.add_css(css)
        selected_id: str | None = None
        filters: dict[str, Any] = {}
        active_path = sample
        report = initial_report
        merge_dialog: Any = None
        previews: dict[str, Any] = {}

        def choose_initial() -> None:
            nonlocal selected_id
            nodes = service.search_experiments()
            selected_id = next((node.node_id for node in nodes if node.node_id == "E004"), nodes[0].node_id if nodes else None)

        choose_initial()

        def select_node(node_id: str) -> None:
            nonlocal selected_id
            selected_id = node_id
            workspace_view.refresh()

        def clear_node() -> None:
            nonlocal selected_id
            selected_id = None
            workspace_view.refresh()

        def project_dialog(create: bool) -> None:
            nonlocal active_path, selected_id, filters, report, merge_dialog
            with ui.dialog() as dialog, ui.card().classes("modal-card gap-3"):
                title = "Create project" if create else "Open project"
                ui.label(title).classes("inspector-title")
                if create:
                    entry = ui.input("Project name").props("outlined").classes("w-full")
                    ui.label(f"Workspace: {workspace}").classes("caption")
                else:
                    entry = ui.input("Project path", value=str(active_path)).props("outlined").classes("w-full")
                    ui.button(
                        "Use sample path", on_click=lambda: entry.set_value(str(sample)),
                    ).props("flat no-caps dense color=primary")

                def activate() -> None:
                    nonlocal active_path, selected_id, filters, report
                    try:
                        if create:
                            report = service.create_project(workspace, entry.value)
                            path = workspace / entry.value.strip()
                        else:
                            if not entry.value.strip():
                                raise ValueError("Enter a project folder path.")
                            path = Path(entry.value.strip()).expanduser()
                            report = service.open_project(path)
                    except (ValueError, OSError) as error:
                        _failure(error)
                        return
                    active_path = path.resolve()
                    filters = {}
                    previews.clear()
                    if merge_dialog is not None:
                        merge_dialog.close()
                    choose_initial()
                    sidebar.refresh()
                    workspace_view.refresh()
                    dialog.close()
                    _success(f"{service.current_graph().project_name} is active.")

                with ui.row().classes("w-full justify-end"):
                    ui.button("Cancel", on_click=dialog.close).props("flat no-caps")
                    ui.button(title, on_click=activate).props("unelevated no-caps")
            dialog.open()

        def edit_experiment(mode: str, source: ExperimentNode | None = None) -> None:
            titles = {"record": "New experiment", "branch": "Branch experiment", "edit": "Edit parameters"}
            with ui.dialog() as dialog, ui.card().classes("modal-card gap-3"):
                ui.label(titles[mode]).classes("inspector-title")
                if source is not None:
                    ui.label(f"{source.node_id} · {source.title}").classes("caption")
                if mode != "edit":
                    fields = {
                        "title": ui.input("Experiment title", value=f"{source.title} — variant" if source else "")
                        .props("outlined dense").classes("w-full")
                    }
                    with ui.row().classes("w-full gap-2 no-wrap"):
                        fields["author"] = ui.input("Author").props("outlined dense").classes("w-1/2")
                        fields["code_file"] = ui.input("Code file").props("outlined dense").classes("w-1/2")
                    fields["expected_outcome"] = ui.input("Expected outcome").props("outlined dense").classes("w-full")
                    fields["equation"] = ui.input("Equation").props("outlined dense").classes("w-full")
                    equation_preview = ui.markdown("", extras=["latex"]).classes("w-full")

                    def show_equation(event: Any) -> None:
                        equation = event.value.strip()
                        equation_preview.set_content(f"$$\n{equation}\n$$" if equation else "")

                    fields["equation"].on_value_change(show_equation)
                    fields["notes"] = ui.textarea("Markdown notes").props("outlined autogrow").classes("w-full")
                ui.label("Overrides" if mode == "branch" else "Parameters").classes("section-title")
                parameters = _parameter_editor(source.parameters if mode == "edit" and source else None)

                def save_experiment() -> None:
                    try:
                        if mode == "edit" and source:
                            node = service.update_experiment_parameters(source.node_id, parameters())
                        else:
                            values = {key: field.value for key, field in fields.items()}
                            if mode == "branch" and source:
                                node = service.branch_experiment(source.node_id, override_rows=parameters(), **values)
                            else:
                                node = service.record_experiment(parameter_rows=parameters(), **values)
                    except (ValueError, OSError) as error:
                        _failure(error)
                        return
                    dialog.close()
                    select_node(node.node_id)
                    _success(f"Saved {node.node_id}.")

                with ui.row().classes("w-full justify-end"):
                    ui.button("Cancel", on_click=dialog.close).props("flat no-caps")
                    ui.button("Save experiment", on_click=save_experiment).props("unelevated no-caps")
            dialog.open()

        def run_action(action: Callable[[str], ExperimentNode], node_id: str) -> None:
            try:
                result = action(node_id)
            except (ValueError, OSError) as error:
                _failure(error)
                return
            workspace_view.refresh()
            _success(f"{result.node_id} is {STATUS_STYLE[result.status][0].lower()}.")

        def record_metric(node: ExperimentNode) -> None:
            with ui.dialog() as dialog, ui.card().classes("modal-card gap-3"):
                ui.label(f"Record metric · {node.node_id}").classes("inspector-title")
                name = ui.input("Metric name").props("outlined dense").classes("w-full")
                value = ui.number("Metric value").props("outlined dense").classes("w-full")

                def save_metric() -> None:
                    try:
                        service.record_metric(node.node_id, name.value, value.value)
                    except (ValueError, OSError) as error:
                        _failure(error)
                        return
                    dialog.close()
                    workspace_view.refresh()
                    _success("Metric saved.")

                with ui.row().classes("w-full justify-end"):
                    ui.button("Cancel", on_click=dialog.close).props("flat no-caps")
                    ui.button("Save metric", on_click=save_metric).props("unelevated no-caps")
            dialog.open()

        def merge_experiments() -> None:
            nonlocal merge_dialog
            nodes = service.search_experiments()
            previews.clear()
            choices: dict[str, Any] = {}
            with ui.dialog() as dialog, ui.card().classes("modal-card gap-3"):
                merge_dialog = dialog
                ui.label("Merge experiments").classes("inspector-title")
                ui.label("Choose at least two completed experiments.").classes("caption")
                title = ui.input("Merge title").props("outlined dense").classes("w-full")
                parents = {
                    node.node_id: ui.checkbox(f"{node.node_id} · {node.title} ({STATUS_STYLE[node.status][0]})")
                    for node in nodes
                }

                @ui.refreshable
                def preview_details() -> None:
                    choices.clear()
                    if not previews:
                        return
                    ui.label("Inherited parameters").classes("section-title")
                    _details(previews["inherited"], "No parameters can be inherited automatically.")
                    ui.label("Parameter conflicts").classes("section-title")
                    if not previews["conflicts"]:
                        ui.label("All supplied values agree.").classes("caption")
                    for key, candidates in previews["conflicts"].items():
                        with ui.column().classes("candidate-row gap-0"):
                            ui.label(key).classes("text-weight-bold")
                            choices[key] = ui.radio(
                                {parent: f"{parent} · {_display_value(value)}" for parent, value in candidates},
                            ).props("inline dense")

                def clear_preview() -> None:
                    previews.clear()
                    preview_details.refresh()

                for parent in parents.values():
                    parent.on_value_change(clear_preview)

                def preview_merge() -> None:
                    parent_ids = [node_id for node_id, checkbox in parents.items() if checkbox.value]
                    try:
                        revision, inherited, conflicts = service.preview_merge(parent_ids)
                    except (ValueError, OSError) as error:
                        clear_preview()
                        _failure(error)
                        return
                    previews.update(revision=revision, parent_ids=parent_ids, inherited=inherited, conflicts=conflicts)
                    preview_details.refresh()

                def confirm() -> None:
                    if not previews:
                        _failure(ValueError("Preview the selected parents before confirming."))
                        return
                    selections = {key: field.value for key, field in choices.items() if field.value is not None}
                    try:
                        result = service.merge_experiments(previews["revision"], previews["parent_ids"], title.value, selections)
                    except (ValueError, OSError) as error:
                        if isinstance(error, StaleMergePreviewError):
                            clear_preview()
                        _failure(error)
                        return
                    previews.clear()
                    dialog.close()
                    select_node(result.node_id)
                    _success(f"Created merged experiment {result.node_id}.")

                with ui.row().classes("w-full items-center justify-between"):
                    ui.button("Preview merge", on_click=preview_merge).props("outline no-caps")
                    ui.button("Open another project", on_click=lambda: project_dialog(False)).props("flat no-caps")
                preview_details()
                with ui.row().classes("w-full justify-end"):
                    ui.button("Cancel", on_click=dialog.close).props("flat no-caps")
                    ui.button("Confirm merge", on_click=confirm).props("unelevated no-caps")
            dialog.open()

        @ui.refreshable
        def sidebar() -> None:
            with ui.element("aside").classes("sidebar"):
                with ui.row().classes("project-tile items-center no-wrap gap-2"):
                    with ui.element("span").classes("project-icon"):
                        ui.icon("folder_open", size="20px")
                    with ui.column().classes("gap-0"):
                        ui.label("Active project").classes("project-label")
                        ui.label(service.current_graph().project_name).classes("project-name")
                with ui.column().classes("gap-0 w-full"):
                    ui.button("New project", icon="create_new_folder", on_click=lambda: project_dialog(True)).props(
                        "flat no-caps"
                    ).classes("side-button w-full")
                    ui.button("Open project", icon="folder_open", on_click=lambda: project_dialog(False)).props(
                        "flat no-caps"
                    ).classes("side-button w-full")
                ui.element("div").classes("side-divider")
                with ui.column().classes("w-full gap-2"):
                    ui.label("Search & filter").classes("section-title")
                    options = {status.value: label for status, (label, _, _, _) in STATUS_STYLE.items()}
                    status = ui.select(options, label="Status", value=filters.get("status"), clearable=True).props(
                        "outlined dense dark"
                    ).classes("w-full")
                    keyword = ui.input("Notes keyword", value=filters.get("keyword") or "").props("outlined dense dark").classes("w-full")
                    parameter = ui.input("Parameter name", value=filters.get("parameter_name") or "").props("outlined dense dark").classes("w-full")
                    with ui.row().classes("w-full no-wrap gap-2"):
                        minimum = ui.number("Min", value=filters.get("min_value")).props("outlined dense dark").classes("w-1/2")
                        maximum = ui.number("Max", value=filters.get("max_value")).props("outlined dense dark").classes("w-1/2")
                    metric = ui.input("Metric name", value=filters.get("metric_name") or "").props("outlined dense dark").classes("w-full")
                    threshold = ui.number("Metric threshold", value=filters.get("threshold")).props("outlined dense dark").classes("w-full")

                    def apply_filters() -> None:
                        nonlocal filters
                        proposed = dict(
                            status=status.value, keyword=keyword.value, parameter_name=parameter.value,
                            min_value=minimum.value, max_value=maximum.value,
                            metric_name=metric.value, threshold=threshold.value,
                        )
                        try:
                            service.search_experiments(**proposed)
                        except (ValueError, OSError) as error:
                            _failure(error)
                            return
                        filters = proposed
                        workspace_view.refresh()

                    def clear_filters() -> None:
                        nonlocal filters
                        filters = {}
                        sidebar.refresh()
                        workspace_view.refresh()

                    keyword.on("keydown.enter", apply_filters)
                    with ui.row().classes("w-full gap-2"):
                        ui.button("Apply", icon="filter_alt", on_click=apply_filters).props("unelevated no-caps").classes("filter-button")
                        ui.button("Clear", on_click=clear_filters).props("flat no-caps").classes("side-button")

        @ui.refreshable
        def workspace_view() -> None:
            nodes = service.search_experiments()
            node_map = {node.node_id: node for node in nodes}
            selected = node_map.get(selected_id)
            lineage = service.get_lineage(selected.node_id) if selected else None
            nearby = {lineage.node_id, *lineage.ancestor_ids, *lineage.descendant_ids} if lineage else set()
            filtered = service.search_experiments(**filters)

            with ui.element("main").classes("content"):
                with ui.element("div").classes("page-heading"):
                    with ui.column().classes("gap-1"):
                        ui.label(service.current_graph().project_name).classes("page-title")
                        ui.label(f"{len(nodes)} experiments · {sum(not n.parent_ids for n in nodes)} baselines").classes("caption")
                    with ui.row().classes("items-center gap-2"):
                        ui.button("Merge experiments", icon="merge", on_click=merge_experiments).props("outline no-caps")
                        ui.button("New experiment", icon="add", on_click=lambda: edit_experiment("record")).props("unelevated no-caps")
                if not report.is_clean():
                    with ui.element("div").classes("project-report"):
                        ui.label("Project load report").classes("section-title")
                        for filename, reason in report.skipped_files:
                            ui.label(f"Skipped {filename}: {reason}").classes("text-sm")
                        for child_id, parent_id in report.removed_links:
                            ui.label(f"Removed missing link {parent_id} → {child_id}").classes("text-sm")

                with ui.element("div").classes("workspace-grid"):
                    with ui.element("div").classes("left-pane"):
                        with ui.column().classes("panel graph-panel gap-3"):
                            with ui.row().classes("w-full items-center justify-between"):
                                ui.label("Experiment lineage").classes("section-title")
                                if selected:
                                    ui.button("Clear selection", on_click=clear_node).props("flat dense no-caps color=primary")
                            with ui.element("div").classes("legend"):
                                for status_value in NodeStatus:
                                    _pill(status_value)
                            if nodes:
                                with ui.element("div").classes("graph-host"):
                                    ui.mermaid(
                                        _mermaid(nodes, selected_id, nearby),
                                        config={"theme": "base", "flowchart": {"htmlLabels": True, "useMaxWidth": True}},
                                        on_node_click=lambda event: select_node(event.node_id),
                                    ).classes("w-full").mark("experiment-graph")
                            else:
                                ui.label("Create an experiment to start the graph.").classes("empty")
                        with ui.column().classes("panel gap-3"):
                            with ui.row().classes("w-full items-center justify-between"):
                                ui.label("Experiments").classes("section-title")
                                ui.label(f"{len(filtered)} of {len(nodes)} shown").classes("caption")
                            if not filtered:
                                ui.label("No matching experiments.").classes("empty")
                            with ui.element("div").classes("node-list"):
                                for node in filtered:
                                    classes = "node-row is-active" if node == selected else "node-row"
                                    with ui.button(on_click=lambda item=node.node_id: select_node(item)).props("flat no-caps").classes(classes).mark(
                                        f"node-{node.node_id}"
                                    ):
                                        ui.label(node.node_id).classes("node-id")
                                        ui.label(node.title).classes("node-name")
                                        _pill(node.status)
                    with ui.column().classes("panel gap-3"):
                        if selected is None:
                            ui.label("Experiment details").classes("section-title")
                            ui.label("Select an experiment from the graph or list.").classes("caption")
                        else:
                            with ui.row().classes("w-full items-center justify-between"):
                                ui.label(selected.node_id).classes("node-id")
                                _pill(selected.status)
                            ui.label(selected.title).classes("inspector-title")
                            with ui.element("div").classes("action-row"):
                                ui.button("Branch", icon="fork_right", on_click=lambda: edit_experiment("branch", selected)).props("outline dense no-caps")
                                ui.button("Edit parameters", icon="edit", on_click=lambda: edit_experiment("edit", selected)).props(
                                    "flat dense no-caps color=primary"
                                )
                            ui.separator()
                            ui.label("Parameters").classes("section-title")
                            _details(selected.parameters, "No parameters yet.")
                            ui.label("Results").classes("section-title")
                            _details(selected.results, "No metrics recorded.")
                            with ui.element("div").classes("action-row"):
                                ui.button("Start", icon="play_arrow", on_click=lambda: run_action(service.start_experiment, selected.node_id)).props(
                                    "flat dense no-caps color=primary"
                                )
                                ui.button("Record metric", on_click=lambda: record_metric(selected)).props("flat dense no-caps color=primary")
                                ui.button("Complete", on_click=lambda: run_action(service.complete_experiment, selected.node_id)).props(
                                    "flat dense no-caps color=positive"
                                )
                                ui.button("Abandon", on_click=lambda: run_action(service.abandon_experiment, selected.node_id)).props(
                                    "flat dense no-caps color=negative"
                                )
                            if selected.executed_at:
                                ui.label(f"Completed {selected.executed_at:%Y-%m-%d %H:%M}").classes("caption")
                            ui.separator()
                            ui.label("Lineage").classes("section-title")
                            if lineage:
                                for label, ids in (("Ancestors", lineage.ancestor_ids), ("Descendants", lineage.descendant_ids)):
                                    with ui.row().classes("w-full items-center gap-1 flex-wrap"):
                                        ui.label(label).classes("caption mr-1")
                                        if not ids:
                                            ui.label("None").classes("caption")
                                        for node_id in ids:
                                            ui.button(node_id, on_click=lambda item=node_id: select_node(item)).props(
                                                "flat dense no-caps color=primary"
                                            )
                            metadata = {
                                key: value for key, value in {
                                    "Author": selected.author, "Code file": selected.code_file,
                                    "Expected outcome": selected.expected_outcome,
                                }.items() if value
                            }
                            if metadata or selected.equation or selected.notes:
                                ui.separator()
                                ui.label("Experiment notes").classes("section-title")
                                _details(metadata, "")
                                if selected.equation:
                                    ui.markdown(f"$$\n{selected.equation}\n$$", extras=["latex"])
                                if selected.notes:
                                    ui.markdown(selected.notes, extras=["latex", "tables", "fenced-code-blocks"])

        with ui.element("header").classes("app-header"):
            with ui.row().classes("items-center gap-2 no-wrap"):
                with ui.element("span").classes("brand-icon"):
                    ui.icon("account_tree", size="20px")
                ui.label("Experiment Notebook").classes("brand")
            with ui.row().classes("items-center gap-2"):
                ui.icon("save", size="17px").classes("text-primary")
                ui.label("Local Markdown workspace").classes("header-caption")
        with ui.element("div").classes("shell"):
            sidebar()
            workspace_view()

    ui.run(host="127.0.0.1", port=port, title="Experiment Notebook", reload=False, show=False)
