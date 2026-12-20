import pytest

from src.domain import (
    ExperimentNode, Lineage, NoOpenProjectError, NodeNotFoundError, NodeStatus,
    NodeStorageRepository, NotebookService,
)


def make_project(base, name, nodes):
    """Create a project folder and save the given nodes with the repository."""
    repo = NodeStorageRepository.create_project(base, name)
    for node in nodes:
        repo.save_node(node)
    return base / name


def node(node_id, parents=(), **kw):
    return ExperimentNode(node_id=node_id, title=f"title {node_id}", parent_ids=list(parents), **kw)


def diamond(base, name="cnn"):
    nodes = [node("E001"), node("E002", ["E001"]), node("E003", ["E001"]), node("E004", ["E002", "E003"])]
    return make_project(base, name, nodes)


def snapshot(project):
    return {p.name: p.read_bytes() for p in sorted(project.rglob("*")) if p.is_file()}


def test_tc_e01_inspect_merged_node(tmp_path):
    service = NotebookService()
    service.open_project(diamond(tmp_path))
    lineage = service.get_lineage("E004")
    assert isinstance(lineage, Lineage)
    assert lineage.node_id == "E004"
    assert sorted(lineage.ancestor_ids[:2]) == ["E002", "E003"]
    assert lineage.ancestor_ids[2:] == ["E001"]
    assert len(lineage.ancestor_ids) == 3
    assert lineage.descendant_ids == []


def test_tc_e02_inspect_root_with_shared_descendant(tmp_path):
    service = NotebookService()
    service.open_project(diamond(tmp_path))
    lineage = service.get_lineage("E001")
    assert lineage.ancestor_ids == []
    assert sorted(lineage.descendant_ids[:2]) == ["E002", "E003"]
    assert lineage.descendant_ids[2:] == ["E004"]
    assert len(lineage.descendant_ids) == 3


def test_tc_e03_isolate_lineage_between_projects(tmp_path):
    cnn = diamond(tmp_path, "cnn")
    resnet = make_project(tmp_path, "resnet", [node("E005"), node("E006", ["E005"])])
    service = NotebookService()
    service.open_project(cnn)
    with pytest.raises(NodeNotFoundError):
        service.get_lineage("E005")
    service.open_project(resnet)
    lineage = service.get_lineage("E005")
    assert lineage.ancestor_ids == []
    assert lineage.descendant_ids == ["E006"]
    for cnn_id in ("E001", "E002", "E003", "E004"):
        with pytest.raises(NodeNotFoundError):
            service.get_lineage(cnn_id)


def test_tc_e04_reject_unknown_node(tmp_path):
    service = NotebookService()
    service.open_project(diamond(tmp_path))
    with pytest.raises(NodeNotFoundError):
        service.get_lineage("E999")


def test_tc_e05_read_only_and_stable_on_reopen(tmp_path):
    project = diamond(tmp_path)
    service = NotebookService()
    service.open_project(project)
    nodes_before = {n.node_id: (list(n.parent_ids), list(n.child_ids)) for n in service.current_graph().all_nodes()}
    files_before = snapshot(project)
    first = service.get_lineage("E004")
    nodes_after = {n.node_id: (list(n.parent_ids), list(n.child_ids)) for n in service.current_graph().all_nodes()}
    assert nodes_after == nodes_before
    assert snapshot(project) == files_before
    service.open_project(project)
    second = service.get_lineage("E004")
    assert second == first
    assert snapshot(project) == files_before


def test_tc_e06_include_non_completed_lineage_node(tmp_path):
    e005 = node("E005")
    e005.status = NodeStatus.IN_PROGRESS
    e006 = node("E006", ["E005"])
    e006.status = NodeStatus.ABANDONED
    project = make_project(tmp_path, "p", [e005, e006])
    service = NotebookService()
    service.open_project(project)
    assert service.get_lineage("E005").descendant_ids == ["E006"]
    assert service.get_lineage("E006").ancestor_ids == ["E005"]


def test_tc_e07_reject_without_open_project(tmp_path):
    service = NotebookService()
    with pytest.raises(NoOpenProjectError):
        service.get_lineage("E001")
    assert list(tmp_path.iterdir()) == []
