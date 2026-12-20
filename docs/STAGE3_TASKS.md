# Stage 3 tasks (UI, demo, report) - one section per person

Read `docs/UI_LAYOUT.md` first (screen, shared state, colors, error messages).
The UI is thin: a panel only calls `NotebookService` and shows results or errors. A panel never checks a rule, never reads or writes files, never changes a node field, and never imports another panel.

## Rules for everyone
1. Start a panel after your Stage 2 PR is merged (your domain methods must work). Pull `main` first.
2. Your file: `src/ui/panel_x.py`. It has one function: `build(service: NotebookService, state: UiState) -> Callable[[], None]`. It draws itself and returns its redraw function. `UiState` is in `src/ui/state.py`. Use `src/ui/panel_a.py` as the example (it is short).
3. Wrap every service call in `try/except Exception as e` and show `ui.notify(f"{type(e).__name__}: {e}", type="negative")`. Keep the form values. On success show `ui.notify("...", type="positive")`, then call `state.refresh()` (and `state.select(...)` when the selection changes).
4. Use your own AI agent (see `docs/STAGE2_TASKS.md` rule 2). Log it in `docs/AI_LOG.md`. Branch `panel-x`, small PR, `git pull origin main` before the PR.
5. Check before the PR: no `if status == ...` or other rule in your panel; the panel works with `python -m src.ui.app` (Duy) or with the small runner in "Try your panel alone" below.
6. Do not edit `design/` or the domain code. If a method is missing or wrong, tell Phuc.

## Common prompt (replace X and the use cases)
```text
Read AGENTS.md, docs/UI_LAYOUT.md, docs/STAGE3_TASKS.md, src/ui/state.py, src/ui/panel_a.py and design/parts/part_X.md.
Create src/ui/panel_x.py with build(service, state) -> Callable[[], None], like panel_a.py, for UC-.. (use cases of my part).
The panel only calls NotebookService methods listed in design/04_class_diagram.puml. It has no business rules, no file access and does not import other panels.
Show errors with ui.notify as in docs/UI_LAYOUT.md. Use the colors and labels from docs/UI_LAYOUT.md.
Do not touch design/ or src/domain/. If a service method is missing or fails, stop and tell me.
```

## Try your panel alone (copy to a file outside the repo, or ask your AI)
```python
from nicegui import ui
from src.domain import NotebookService
from src.ui.state import UiState
from src.ui import panel_x   # your panel
service, state, box = NotebookService(), UiState(), {}
state.refresh = lambda: box["redraw"]()
@ui.page("/")
def page():
    box["redraw"] = panel_x.build(service, state)
ui.run(port=8080, reload=False)
```
Open a project first (the runner has no panel A): call `service.open_project(Path("sample_projects/image-classification"))` before `ui.run`.

## Phuc - panel A (done) and panel B
- Panel A: `src/ui/panel_a.py` (UC-01) is on `main`.
- Panel B: `src/ui/panel_b.py` for UC-02 (record experiment, branch, edit parameters). Tab *Experiment*.

## Anh - panel C (merge), tab *Merge*
- `src/ui/panel_c.py`, UC-03: choose two or more COMPLETED parents, preview, choose a value for each clashing parameter, confirm. Dropping the preview when a project is opened (UC-03 A3): redraw clears it.

## Trang - panel D (run and search), tabs *Run* and *Search*
- `src/ui/panel_d.py`, UC-04 and UC-06: start, record metric, complete, abandon for the selected node; search filters and results.
- Search: when all filters are empty do NOT call `search_experiments`; show `current_graph().all_nodes()` (see `docs/UI_LAYOUT.md`). A result click calls `state.select(node_id)`.

## An - panel E (graph view), middle column
- `src/ui/panel_e.py`, UC-05: Mermaid graph colored by status, node click and node dropdown call `state.select`, lineage lists, *Clear selection* button.

## Duy - `src/ui/app.py`, demo, report
1. After the panels are merged: create `src/ui/app.py`: header (project name, node count, baseline, skipped count), three columns, right tabs, the `UiState` with `select` and `refresh` that call every panel's redraw function. App runs with `python -m src.ui.app`.
2. Run the demo script `docs/DEMO_SCRIPT.md` on the real app, including error cases. Send problems to the panel owner.
3. Merge the 2-page reflection (one paragraph from each person) and the interview evidence (20 minutes needed).
4. Tag `m4-final-submission` only after Phuc checks that the demo runs, `pytest -q` passes, and `git diff m2-design-freeze m3-domain-verified -- design/` is explained.

## Everyone - before the demo (Tue 22/12)
- One reflection paragraph in `docs/REFLECTION.md` (what the AI did, what you decided, what you fixed).
- Rehearse your part of `docs/DEMO_SCRIPT.md`, including one error case.
- Be able to explain, for your own method: where it is in the UML, which rule it enforces, and which test fails if you remove the rule.
