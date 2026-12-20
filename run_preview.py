"""Launch a local notebook against a writable copy of the example data."""

from __future__ import annotations

import argparse
from pathlib import Path
from shutil import copytree, rmtree
from tempfile import mkdtemp

from src.ui.app import run

ROOT = Path(__file__).resolve().parent


def prepare_workspace(workspace: Path) -> Path:
    workspace.mkdir(parents=True, exist_ok=True)
    for name in ("image-classification", "resnet-baseline"):
        target = workspace / name
        if not target.exists():
            staging = Path(mkdtemp(prefix="sample-", dir=workspace))
            try:
                copytree(ROOT / "sample_projects" / name, staging / name)
                (staging / name).rename(target)
            finally:
                rmtree(staging)
    return workspace / "image-classification"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8088)
    parser.add_argument("--workspace", type=Path, default=ROOT / ".preview-data")
    args = parser.parse_args()
    workspace = args.workspace.resolve()
    run(workspace=workspace, sample=prepare_workspace(workspace), port=args.port)
