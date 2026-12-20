"""Shared UI state (docs/UI_LAYOUT.md section 2). No business rules here."""
from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Callable

if TYPE_CHECKING:
    from src.domain import LoadReport


@dataclass
class UiState:
    selected_id: str | None = None
    report: object | None = None                                  # panel A: last LoadReport, for the header
    report: LoadReport | None = None                              # panel A: last load report; app.py shows its skipped count
    select: Callable[[str | None], None] = lambda node_id: None   # app.py: set selected_id, redraw all panels
    refresh: Callable[[], None] = lambda: None                    # app.py: redraw all panels after a change
