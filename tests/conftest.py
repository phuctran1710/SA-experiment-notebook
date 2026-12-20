"""Reusable isolated Project B fixtures."""

from pathlib import Path
from shutil import copytree

import pytest

from src.domain.service import NotebookService

DEMO = Path(__file__).resolve().parents[1] / "sample_projects" / "image-classification"
RESNET_DEMO = DEMO.parent / "resnet-baseline"


@pytest.fixture
def notebook(tmp_path):
    service = NotebookService()
    service.create_project(tmp_path, "sandbox")
    return service, tmp_path / "sandbox"


@pytest.fixture
def sample(tmp_path):
    path = tmp_path / "sample"
    copytree(DEMO, path)
    service = NotebookService()
    service.open_project(path)
    return service, path


@pytest.fixture
def resnet_project(tmp_path):
    path = tmp_path / "resnet"
    copytree(RESNET_DEMO, path)
    return path
