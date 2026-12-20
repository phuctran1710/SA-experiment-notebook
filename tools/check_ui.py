"""Check that src/ui/ stays thin (AGENTS.md section 3): no files, no repository, no business rules.

Run from the repo root:  python tools/check_ui.py
Exit code 0 = nothing suspicious, 1 = something to look at.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = [
    (r"\bimport yaml\b|\bfrom yaml\b", "UI must not read or write YAML"),
    (r"NodeStorageRepository|ExperimentGraph\b", "UI must only use NotebookService (not repository or graph classes)"),
    (r"\bopen\(|\.read_text\(|\.write_text\(|os\.replace|shutil", "UI must not read or write files"),
    (r"\.status\s*(==|!=|in\b)|==\s*NodeStatus|NodeStatus\.\w+\s*(==|!=)", "UI must not check a status (business rule)"),
    (r"CycleDetectedError|ParametersLockedError|MissingMetricError|raise\s+\w*Error", "UI must not decide or raise domain errors"),
    (r"\.(status|parameters|results|parent_ids|child_ids|executed_at)\s*(=|\[.*\]\s*=)(?!=)", "UI must not change node fields"),
    (r"from\s+\.panel_|import\s+panel_", "A panel must not import another panel"),
]


def main() -> int:
    problems = 0
    for path in sorted((ROOT / "src" / "ui").glob("*.py")):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for pattern, message in RULES:
                if re.search(pattern, line) and not line.strip().startswith("#"):
                    print(f"{path.relative_to(ROOT)}:{number}: {message}\n    {line.strip()}")
                    problems += 1
    print("OK: no rule found in src/ui" if not problems else f"{problems} thing(s) to check")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
