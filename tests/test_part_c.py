"""Part C contract tests for UC-03 Merge Experiments."""

from copy import deepcopy
from dataclasses import replace
from datetime import datetime
from unittest.mock import Mock

import pytest
import yaml

from src.domain import (
    CycleDetectedError,
    ExperimentGraph,
    ExperimentNode,
    IneligibleMergeParentError,
    InvalidExperimentInputError,
    LoadReport,
    NodeNotFoundError,
    NodeStatus,
    NodeStorageRepository,
    NotebookService,
    NoOpenProjectError,
    ProjectNotFoundError,
    StaleMergePreviewError,
    UnresolvedMergeConflictError,
)


PARENTS = ["E002", "E003"]
CHOICES = {"lr": "E002", "epochs": "E003"}
SHARED_PARAMETERS = {"model": "cnn", "batch_size": 64}
MERGED_PARAMETERS = {**SHARED_PARAMETERS, "lr": 0.001, "epochs": 50}


def _node(node_id, parents=(), **fields):
    return ExperimentNode(node_id, f"Experiment {node_id}", parent_ids=list(parents), **fields)


def _parents():
    completed_fields = {
        "status": NodeStatus.COMPLETED,
        "executed_at": datetime(2026, 12, 13, 14, 0),
        "results": {"accuracy": 0.95},
    }
    return [
        _node("E001"),
        _node(
            "E002", ["E001"],
            parameters={**SHARED_PARAMETERS, "lr": 0.001, "epochs": 20},
            **completed_fields,
        ),
        _node(
            "E003", ["E001"],
            parameters={**SHARED_PARAMETERS, "lr": 0.01, "epochs": 50},
            **completed_fields,
        ),
    ]


def _create_project(tmp_path, name, nodes):
    repository = NodeStorageRepository.create_project(tmp_path, name)
    for node in nodes:
        repository.save_node(node)
    return repository.project_dir


def _snapshot(service, project):
    return (
        deepcopy(service.current_graph().all_nodes()),
        {path.name: path.read_bytes() for path in (project / "nodes").glob("*.md")},
    )


@pytest.fixture
def project(tmp_path):
    return _create_project(tmp_path, "cnn", _parents())


@pytest.fixture
def service(project):
    notebook = NotebookService()
    notebook.open_project(project)
    return notebook


def test_tc_c01_preview_selected_parents(service, project):
    before = _snapshot(service, project)

    _, inherited, conflicts = service.preview_merge(PARENTS)

    assert inherited == SHARED_PARAMETERS
    assert conflicts == {
        "lr": [("E002", 0.001), ("E003", 0.01)],
        "epochs": [("E002", 20), ("E003", 50)],
    }
    assert _snapshot(service, project) == before


def test_tc_c02_confirm_valid_conflict_selections(service, project):
    before_nodes, before_files = _snapshot(service, project)
    revision, _, _ = service.preview_merge(PARENTS)

    merged = service.merge_experiments(revision, PARENTS, "Merged CNN", CHOICES)

    assert merged.node_id == "E004"
    assert merged.title == "Merged CNN"
    assert merged.status is NodeStatus.PLANNED
    assert merged.parameters == MERGED_PARAMETERS
    assert merged.parent_ids == PARENTS
    assert merged.results == {}
    assert merged.executed_at is None
    graph = service.current_graph()
    assert graph.get(merged.node_id) == merged
    for previous in before_nodes:
        current = graph.get(previous.node_id)
        if previous.node_id in PARENTS:
            assert current == replace(previous, child_ids=[*previous.child_ids, merged.node_id])
        else:
            assert current == previous
    _, after_files = _snapshot(service, project)
    assert set(after_files) - set(before_files) == {"E004.md"}
    assert {name: after_files[name] for name in before_files} == before_files


def test_tc_c03_confirm_without_conflicts(tmp_path):
    nodes = _parents()
    for parent in nodes[1:]:
        parent.parameters = SHARED_PARAMETERS.copy()
    project = _create_project(tmp_path, "matching", nodes)
    service = NotebookService()
    service.open_project(project)

    revision, inherited, conflicts = service.preview_merge(PARENTS)
    assert inherited == SHARED_PARAMETERS
    assert conflicts == {}

    merged = service.merge_experiments(revision, PARENTS, "No conflicts", {})

    assert merged.parameters == inherited
    assert merged.parent_ids == PARENTS
    assert [node.node_id for node in service.current_graph().all_nodes()] == [
        "E001", "E002", "E003", merged.node_id,
    ]
    assert (project / "nodes" / f"{merged.node_id}.md").is_file()
    for parent_id in PARENTS:
        assert merged.node_id in service.current_graph().get(parent_id).child_ids


@pytest.mark.parametrize("three_parents", [False, True], ids=["inherited", "conflicting"])
def test_tc_c04_preview_absent_parameter(tmp_path, three_parents):
    nodes = _parents()
    nodes[1].parameters["dropout"] = 0.2
    parent_ids = PARENTS.copy()
    if three_parents:
        nodes[2].parameters["dropout"] = 0.4
        nodes.append(replace(nodes[1], node_id="E004", parameters=SHARED_PARAMETERS.copy()))
        parent_ids.append("E004")
    project = _create_project(tmp_path, "dropout", nodes)
    service = NotebookService()
    service.open_project(project)

    _, inherited, conflicts = service.preview_merge(parent_ids)

    if three_parents:
        assert "dropout" not in inherited
        assert conflicts["dropout"] == [("E002", 0.2), ("E003", 0.4)]
    else:
        assert inherited["dropout"] == 0.2
        assert "dropout" not in conflicts


def test_tc_c05_preview_without_active_project():
    with pytest.raises(NoOpenProjectError):
        NotebookService().preview_merge(PARENTS)


@pytest.mark.parametrize("parent_ids", [["E002"], ["E002", "E002"]])
def test_tc_c06_preview_with_too_few_distinct_parents(service, parent_ids):
    with pytest.raises(InvalidExperimentInputError):
        service.preview_merge(parent_ids)


def test_tc_c07_preview_parent_from_other_project(tmp_path, service, project):
    _create_project(tmp_path, "other", [_node("E099", status=NodeStatus.COMPLETED)])
    before = _snapshot(service, project)

    with pytest.raises(NodeNotFoundError, match="E099"):
        service.preview_merge(["E002", "E099"])

    assert _snapshot(service, project) == before


@pytest.mark.parametrize("epoch_source", [None, "E001"], ids=["missing-choice", "invalid-choice"])
def test_tc_c08_confirm_unresolved_conflict(
    service, project, monkeypatch, epoch_source,
):
    before = _snapshot(service, project)
    revision, _, _ = service.preview_merge(PARENTS)
    choices = {"lr": "E002"}
    if epoch_source is not None:
        choices["epochs"] = epoch_source
    save_node = Mock()
    monkeypatch.setattr(NodeStorageRepository, "save_node", save_node)

    with pytest.raises(UnresolvedMergeConflictError) as error:
        service.merge_experiments(revision, PARENTS, "Unresolved", choices)

    assert error.value.unresolved_keys == ["epochs"]
    save_node.assert_not_called()
    assert _snapshot(service, project) == before


def test_tc_c09_reject_cycle_producing_edge():
    graph = ExperimentGraph.from_nodes(
        "cnn", [*_parents(), _node("E004", PARENTS)], LoadReport(),
    )
    before = deepcopy(graph.all_nodes())

    with pytest.raises(CycleDetectedError):
        graph.add_edge("E004", "E001")

    assert graph.all_nodes() == before


def test_tc_c10_failed_persistence_keeps_active_graph(
    service, project, monkeypatch,
):
    active_graph = service.current_graph()
    before = _snapshot(service, project)
    revision, _, _ = service.preview_merge(PARENTS)
    safe_write = Mock(side_effect=OSError("Simulated write failure"))
    monkeypatch.setattr(NodeStorageRepository, "_safe_write", safe_write)

    with pytest.raises(OSError, match="Simulated write failure"):
        service.merge_experiments(revision, PARENTS, "Save fails", CHOICES)

    safe_write.assert_called_once()
    assert service.current_graph() is active_graph
    assert _snapshot(service, project) == before


@pytest.mark.parametrize("confirm", [False, True], ids=["preview", "confirm"])
@pytest.mark.parametrize("status", [NodeStatus.PLANNED, NodeStatus.IN_PROGRESS, NodeStatus.ABANDONED])
def test_tc_c11_reject_ineligible_parent(service, project, confirm, status):
    revision, _, _ = service.preview_merge(PARENTS)
    service.current_graph().get("E003").status = status
    before = _snapshot(service, project)

    with pytest.raises(IneligibleMergeParentError) as error:
        if confirm:
            service.merge_experiments(revision, PARENTS, "Ineligible parent", CHOICES)
        else:
            service.preview_merge(PARENTS)

    assert error.value.parent_ids == ["E003"]
    assert _snapshot(service, project) == before


@pytest.mark.parametrize("back_to_original", [False, True], ids=["switch-to-b", "return-to-a"])
def test_tc_c12_reject_stale_preview(tmp_path, service, project, monkeypatch, back_to_original):
    other = _create_project(tmp_path, "other", _parents())
    revision, _, _ = service.preview_merge(PARENTS)
    service.open_project(other)
    if back_to_original:
        service.open_project(project)
    active_project = project if back_to_original else other
    before = _snapshot(service, active_project)
    lookup = Mock(side_effect=AssertionError("A stale preview must not look up a parent"))
    save_node = Mock()
    monkeypatch.setattr(ExperimentGraph, "get", lookup)
    monkeypatch.setattr(NodeStorageRepository, "save_node", save_node)

    with pytest.raises(StaleMergePreviewError):
        service.merge_experiments(revision, PARENTS, "Stale preview", CHOICES)

    lookup.assert_not_called()
    save_node.assert_not_called()
    assert _snapshot(service, active_project) == before


def test_tc_c13_preview_survives_failed_project_open(
    tmp_path, service, project,
):
    revision, _, _ = service.preview_merge(PARENTS)
    active_graph = service.current_graph()
    invalid_project = tmp_path / "not-a-project"
    invalid_project.mkdir()

    with pytest.raises(ProjectNotFoundError):
        service.open_project(invalid_project)

    assert service.current_graph() is active_graph
    merged = service.merge_experiments(revision, PARENTS, "Still valid", CHOICES)
    assert (project / "nodes" / f"{merged.node_id}.md").is_file()
    assert service.current_graph().get(merged.node_id) == merged


def test_tc_c14_reopen_merged_node(service, project):
    revision, _, _ = service.preview_merge(PARENTS)
    merged = service.merge_experiments(revision, PARENTS, "Persisted merge", CHOICES)
    node_file = project / "nodes" / f"{merged.node_id}.md"
    metadata = yaml.safe_load(node_file.read_text(encoding="utf-8").split("---", 2)[1])

    assert metadata["parent_ids"] == PARENTS
    assert "child_ids" not in metadata
    report = service.open_project(project)

    assert report.is_clean()
    graph = service.current_graph()
    assert graph.get(merged.node_id) == merged
    for parent_id in PARENTS:
        assert graph.get(parent_id).child_ids == [merged.node_id]
