# UI Layout (one page)

Owner: An (Part E). Read this before you build your panel, so the five panels fit together.
Rules from `AGENTS.md` section 3 still apply: a panel only calls `NotebookService`, checks no
business rule, never reads or writes files and never changes entity fields directly.

## 1. Screen

One NiceGUI page, three columns. The graph stays in the middle and is always visible.

```
+---------------------------------------------------------------------------------------+
| Experiment Notebook   Project: image-classification   4 nodes · baseline E001 · 0 skipped |
+----------------+-------------------------------------------+--------------------------+
| A  PROJECTS    | E  GRAPH (ui.mermaid, left to right)      | [Experiment][Merge]      |
| New project    |   E001 -> E002 -> E004                    | [Run][Search]            |
| Open project   |       \-> E003 -/                         |  B  record / branch /    |
| Load report    |                                           |     edit parameters      |
|  loaded, root, |-------------------------------------------|  C  merge preview,       |
|  skipped files | E  LINEAGE of the selected node           |     conflicts, confirm   |
|  (stays until  |  Ancestors (nearest first)                |  D  start, metric,       |
|  next open)    |  Descendants (nearest first)              |     complete, abandon    |
|                |  [Clear selection]                        |  D  search filters, list |
+----------------+-------------------------------------------+--------------------------+
  280 px                     flexible                                 420 px
```

| Region | Panel file | Owner | Use cases |
|---|---|---|---|
| Left column | `src/ui/panel_a.py` | Phuc | UC-01 |
| Middle column | `src/ui/panel_e.py` | An | UC-05 |
| Right tab *Experiment* | `src/ui/panel_b.py` | Phuc (for Hoang) | UC-02 |
| Right tab *Merge* | `src/ui/panel_c.py` | Anh | UC-03 |
| Right tabs *Run* and *Search* | `src/ui/panel_d.py` | Trang | UC-04, UC-06 |
| Header, columns, tabs, shared state | `src/ui/app.py` | Duy | joins the panels |

## 2. How the panels talk to each other

Panels never import each other. They share only `NotebookService` and one small state object
that `app.py` creates:

```python
@dataclass
class UiState:
    selected_id: str | None = None            # the node the researcher is looking at
    select: Callable[[str | None], None]      # app.py: set selected_id, then redraw all panels
    refresh: Callable[[], None]               # app.py: redraw all panels after a successful change

def build(service: NotebookService, state: UiState) -> Callable[[], None]:
    """Each panel_x.py draws itself and returns its own redraw function."""
```

- **Selecting a node:** a click in the graph (panel E) or on a search result (panel D) calls
  `state.select(node_id)`. Panels B, C and D then show that node as the default target.
- **After a change:** a panel calls the service; on success it calls `state.refresh()`, so the
  graph, the lineage and the lists show the saved state.
- **After opening a project:** panel A calls `state.select(None)` and `state.refresh()`. Panel C
  drops its merge preview (UC-03 A3).

## 3. Same look in every panel

| Item | Rule |
|---|---|
| Status colors | COMPLETED green `#1d8a4c`, IN_PROGRESS blue `#2f6fd6`, PLANNED grey `#8a94ad`, ABANDONED red `#c0284a` (graph and labels) |
| Selection | Selected node: magenta border `#e0115f`. Lineage: normal. Other nodes: dimmed (opacity 0.35) |
| Errors | Wrap every service call in `try/except Exception as e` (the exceptions of the class diagram and storage errors); show `ui.notify(f"{type(e).__name__}: {e}", type="negative")`. Keep the form values so the researcher can fix them |
| Success | `ui.notify("<what happened>", type="positive")`, for example "E005 saved as PLANNED" |
| Search (panel D) | `NotebookService.search_experiments` raises `InvalidSearchCriteriaError` when no filter is active. When the researcher clears all filters, do NOT call search: show all experiments from `current_graph().all_nodes()`. Treat returned nodes as read-only |
| Empty states | No project: "Create or open a project". Empty project: "No experiments yet". No search match: "No matching experiments" |
| Labels | English, same words as the use cases: Record experiment, Branch, Merge, Start, Record metric, Complete, Abandon |

## 4. Panel E (graph view) in detail

- Mermaid `flowchart LR`, one box per node: `E002<br/>Lower learning rate`, class by status.
- `ui.mermaid(..., on_node_click=...)` calls `state.select(node_id)`. A node dropdown under the
  graph does the same (UC-05 trigger "pick a node id from the node list").
- On select: `service.get_lineage(node_id)`; highlight the node and its lineage, dim the rest;
  list ancestors and descendants with status, parameters and results (read with
  `service.current_graph().get(id)`). The baseline shows "E001 is the baseline".
- *Clear selection* button: `state.select(None)` (UC-05 A7).

**Decision: An.** Three columns with the graph always in the middle (not one tab per use case),
because every use case changes the graph and the researcher should see the result at once.
**Decision: An.** Shared selection through `UiState.select`, so panels stay independent files.
**Decision: An.** *Clear selection* is a button, because a click on the Mermaid background has no event.
