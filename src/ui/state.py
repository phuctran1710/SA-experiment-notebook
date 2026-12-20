"""Shared UI state (docs/UI_LAYOUT.md section 2). No business rules here."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass
class UiState:
    selected_id: str | None = None
    select: Callable[[str | None], None] = lambda node_id: None   # app.py: set selected_id, redraw all panels
    refresh: Callable[[], None] = lambda: None                    # app.py: redraw all panels after a change
