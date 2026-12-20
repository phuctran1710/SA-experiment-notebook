"""Lineage (design/04_class_diagram.puml)."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Lineage:
    node_id: str
    ancestor_ids: list[str] = field(default_factory=list)
    descendant_ids: list[str] = field(default_factory=list)
