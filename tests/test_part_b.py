import pytest

from src.domain import (
    ExperimentNode, InvalidExperimentInputError, NodeNotFoundError, NodeStatus,
    NodeStorageRepository, NotebookService, ParametersLockedError,
)


def project_with(tmp_path, nodes, name="p"):
    """Part A fixture: save nodes with the repository, then open the project."""
    repo = NodeStorageRepository.create_project(tmp_path, name)
    for item in nodes:
        repo.save_node(item)
    service = NotebookService()
    service.open_project(tmp_path / name)
    return service, tmp_path / name


def node_file(project, node_id):
    return project / "nodes" / f"{node_id}.md"


def node_files(project):
    return sorted(p.name for p in (project / "nodes").iterdir())


def final_node(status):
    return ExperimentNode(
        node_id="E001", title="baseline", status=status,
        parameters={"lr": 0.01, "batch_size": 32}, results={"accuracy": 0.9},
    )


def test_tc_b01_record_a_root(tmp_path):
    service = NotebookService()
    service.create_project(tmp_path, "p")
    node = service.record_experiment(
        "Baseline", [("lr", 0.01), (" epochs ", 20), ("model", "cnn")],
        "Phuc", "train.py", r"\alpha", "acc > 0.9", "notes",
    )
    assert node.node_id == "E001"
    assert node.status == NodeStatus.PLANNED
    assert node.parent_ids == [] and node.results == {} and node.executed_at is None
    assert node.parameters == {"lr": 0.01, "epochs": 20, "model": "cnn"}
    assert service.current_graph().get("E001") is node
    assert node_file(tmp_path / "p", "E001").is_file()


def test_tc_b02_branch_a_completed_node(tmp_path):
    parent = final_node(NodeStatus.COMPLETED)
    service, project = project_with(tmp_path, [parent])
    child = service.branch_experiment("E001", "Lower lr", [("lr", 0.005)], "", "", "", "", "")
    assert child.status == NodeStatus.PLANNED
    assert child.parent_ids == ["E001"]
    assert child.parameters == {"lr": 0.005, "batch_size": 32}
    assert child.results == {} and child.executed_at is None
    stored_parent = service.current_graph().get("E001")
    assert stored_parent.parameters == {"lr": 0.01, "batch_size": 32}
    assert stored_parent.results == {"accuracy": 0.9}
    assert stored_parent.status == NodeStatus.COMPLETED
    assert stored_parent.child_ids == [child.node_id]
    assert node_file(project, child.node_id).is_file()


def test_tc_b03_lock_completed_parameters(tmp_path):
    service, project = project_with(tmp_path, [final_node(NodeStatus.COMPLETED)])
    before = node_file(project, "E001").read_text(encoding="utf-8")
    with pytest.raises(ParametersLockedError):
        service.update_experiment_parameters("E001", [("lr", 0.5)])
    assert service.current_graph().get("E001").parameters == {"lr": 0.01, "batch_size": 32}
    assert node_file(project, "E001").read_text(encoding="utf-8") == before


def test_tc_b04_reject_missing_source(tmp_path):
    service, project = project_with(tmp_path, [final_node(NodeStatus.COMPLETED)])
    graph = service.current_graph()
    with pytest.raises(NodeNotFoundError):
        service.branch_experiment("E099", "x", [], "", "", "", "", "")
    assert service.current_graph() is graph
    assert [n.node_id for n in graph.all_nodes()] == ["E001"]
    assert graph.get("E001").child_ids == []
    assert node_files(project) == ["E001.md"]


def test_tc_b05_reject_duplicate_names(tmp_path):
    service = NotebookService()
    service.create_project(tmp_path, "p")
    with pytest.raises(InvalidExperimentInputError):
        service.record_experiment("t", [("lr", 1), (" lr ", 2)], "", "", "", "", "")
    assert service.current_graph().all_nodes() == []
    assert node_files(tmp_path / "p") == []


def test_tc_b06_handle_save_failure(tmp_path, monkeypatch):
    service, project = project_with(tmp_path, [final_node(NodeStatus.COMPLETED)])
    graph = service.current_graph()

    def failing_save(self, node):
        raise OSError("disk full")

    monkeypatch.setattr(NodeStorageRepository, "save_node", failing_save)
    with pytest.raises(OSError):
        service.branch_experiment("E001", "child", [], "", "", "", "", "")
    assert service.current_graph() is graph
    assert [n.node_id for n in graph.all_nodes()] == ["E001"]
    assert graph.get("E001").child_ids == []
    assert node_files(project) == ["E001.md"]


def test_tc_b07_keep_branch_parameters_independent(tmp_path):
    service, _ = project_with(tmp_path, [final_node(NodeStatus.COMPLETED)])
    child = service.branch_experiment("E001", "child", [], "", "", "", "", "")
    service.update_experiment_parameters(child.node_id, [("lr", 0.5), ("batch_size", 8)])
    graph = service.current_graph()
    assert graph.get(child.node_id).parameters == {"lr": 0.5, "batch_size": 8}
    assert graph.get("E001").parameters == {"lr": 0.01, "batch_size": 32}


def test_tc_b08_restore_branch_after_reopening(tmp_path):
    service = NotebookService()
    service.create_project(tmp_path, "p")
    service.record_experiment("Root", [("lr", 0.1)], "An", "a.py", r"$\alpha$", "ok", "Notes: $x^2$ ünï")
    service.branch_experiment("E001", "Child", [("lr", 0.2)], "Bo", "b.py", r"\beta", "better", "Child $\\gamma$")
    reopened = NotebookService()
    report = reopened.open_project(tmp_path / "p")
    assert report.is_clean()
    graph = reopened.current_graph()
    root, child = graph.get("E001"), graph.get("E002")
    assert child.parent_ids == ["E001"]
    assert root.child_ids == ["E002"]
    assert (root.author, root.equation, root.notes) == ("An", r"$\alpha$", "Notes: $x^2$ ünï")
    assert (child.author, child.code_file, child.expected_outcome) == ("Bo", "b.py", "better")
    assert child.notes == "Child $\\gamma$" and child.parameters == {"lr": 0.2}


def test_tc_b09_reject_a_second_baseline(tmp_path):
    service = NotebookService()
    service.create_project(tmp_path, "p")
    service.record_experiment("Root", [("lr", 0.1)], "", "", "", "", "")
    project = tmp_path / "p"
    before = node_file(project, "E001").read_text(encoding="utf-8")
    graph = service.current_graph()
    with pytest.raises(InvalidExperimentInputError):
        service.record_experiment("Second", [("lr", 0.2)], "", "", "", "", "")
    assert service.current_graph() is graph
    assert [n.node_id for n in graph.all_nodes()] == ["E001"]
    assert node_files(project) == ["E001.md"]
    assert node_file(project, "E001").read_text(encoding="utf-8") == before


def test_tc_b10_lock_abandoned_parameters(tmp_path):
    service, project = project_with(tmp_path, [final_node(NodeStatus.ABANDONED)])
    before = node_file(project, "E001").read_text(encoding="utf-8")
    with pytest.raises(ParametersLockedError):
        service.update_experiment_parameters("E001", [("lr", 0.5)])
    assert service.current_graph().get("E001").parameters == {"lr": 0.01, "batch_size": 32}
    assert node_file(project, "E001").read_text(encoding="utf-8") == before
