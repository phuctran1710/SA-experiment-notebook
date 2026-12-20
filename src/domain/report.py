"""LoadReport (design/04_class_diagram.puml)."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class LoadReport:
    loaded: list[str] = field(default_factory=list)
    skipped_files: list[tuple[str, str]] = field(default_factory=list)
    reserved_ids: list[str] = field(default_factory=list)
    removed_links: list[tuple[str, str]] = field(default_factory=list)
    roots: list[str] = field(default_factory=list)

    def is_clean(self) -> bool:
        """UC-01: True when nothing was skipped and no link was removed."""
        return not self.skipped_files and not self.removed_links
