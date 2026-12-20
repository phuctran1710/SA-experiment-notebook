from datetime import datetime

import pytest
import yaml

from src.domain import (
    CycleDetectedError, ExperimentNode, InvalidExperimentInputError, MultipleRootsError,
    NoOpenProjectError, NodeNotFoundError,
    NodeStatus, NodeStorageRepository, NotebookService, ProjectAlreadyExistsError,
    ProjectNotFoundError,
)

KEY_ORDER = [
    "schema_version", "node_id", "title", "status", "created_at", "executed_at", "author",
    "code_file", "equation", "expected_outcome", "parent_ids", "parameters", "results",
]


def make_project(base, name, nodes):
    """Create a project folder and save the given nodes with the repository."""
    repo = NodeStorageRepository.create_project(base, name)
    for node in nodes:
        repo.save_node(node)
    return base / name


def node(node_id, parents=(), **kw):
    return ExperimentNode(node_id=node_id, title=f"title {node_id}", parent_ids=list(parents), **kw)


def raw_file(project, name, text):
    (project / "nodes" / name).write_text(text, encoding="utf-8")


def test_tc_a01_create_project(tmp_path):
    service = NotebookService()
    report = service.create_project(tmp_path, "demo")
    assert (tmp_path / "demo" / "project.yaml").is_file()
    assert (tmp_path / "demo" / "nodes").is_dir()
    assert service.current_graph().all_nodes() == []
    assert service.current_graph().project_name == "demo"
    assert report.is_clean()


def test_tc_a02_name_already_used(tmp_path):
    service = NotebookService()
    service.create_project(tmp_path, "demo")
    before = (tmp_path / "demo" / "project.yaml").read_text(encoding="utf-8")
    with pytest.raises(ProjectAlreadyExistsError):
        service.create_project(tmp_path, "demo")
    assert (tmp_path / "demo" / "project.yaml").read_text(encoding="utf-8") == before
    assert sorted(p.name for p in (tmp_path / "demo").iterdir()) == ["nodes", "project.yaml"]


def test_tc_a03_open_folder_that_is_not_a_project(tmp_path):
    service = NotebookService()
    service.create_project(tmp_path, "P1")
    graph = service.current_graph()
    (tmp_path / "plain").mkdir()
    with pytest.raises(ProjectNotFoundError):
        service.open_project(tmp_path / "plain")
    assert service.current_graph() is graph
    assert service.current_graph().project_name == "P1"


def test_tc_a04_save_and_reload_one_node(tmp_path):
    original = ExperimentNode(
        node_id="E001", title="Huấn luyện mô hình 学习率", status=NodeStatus.COMPLETED,
        created_at=datetime(2026, 12, 13, 15, 10, 0, 123456), executed_at=datetime(2026, 12, 14, 9, 30),
        author="Phúc", code_file="train_cnn.py", equation=r"\theta_{t+1} = \theta_t - \eta \nabla L",
        expected_outcome="Accuracy > 0.90", parameters={"lr": 0.001, "epochs": 20, "model": "cnn"},
        results={"accuracy": 0.93, "loss": 0.2}, notes="Ghi chú: $\\alpha + \\beta$\nSecond line: tiếng Việt\n",
    )
    project = make_project(tmp_path, "p", [original])
    service = NotebookService()
    report = service.open_project(project)
    assert report.is_clean()
    assert service.current_graph().get("E001") == original


def test_tc_a05_links_are_rebuilt(tmp_path):
    project = make_project(tmp_path, "p", [
        node("E001"), node("E002", ["E001"]), node("E003", ["E001"]), node("E004", ["E002", "E003"]),
    ])
    for line in (project / "nodes" / "E001.md").read_text(encoding="utf-8").splitlines():
        assert not line.startswith("child_ids")
    service = NotebookService()
    service.open_project(project)
    graph = service.current_graph()
    assert graph.get("E001").child_ids == ["E002", "E003"]
    assert graph.get("E004").parent_ids == ["E002", "E003"]
    assert graph.get("E002").child_ids == ["E004"]


def test_tc_a06_reject_project_with_two_roots(tmp_path):
    service = NotebookService()
    service.create_project(tmp_path, "valid")
    graph = service.current_graph()
    two_roots = make_project(tmp_path, "two", [node("E001"), node("E002")])
    with pytest.raises(MultipleRootsError) as info:
        service.open_project(two_roots)
    assert sorted(info.value.root_ids) == ["E001", "E002"]
    assert service.current_graph() is graph


def test_tc_a07_broken_yaml_file(tmp_path):
    project = make_project(tmp_path, "p", [node("E001"), node("E002", ["E001"])])
    raw_file(project, "E003.md", "---\ntitle: [unclosed\n  : : bad\n---\nnotes")
    service = NotebookService()
    report = service.open_project(project)
    assert sorted(n.node_id for n in service.current_graph().all_nodes()) == ["E001", "E002"]
    assert [name for name, _ in report.skipped_files] == ["E003.md"]
    assert report.skipped_files[0][1]
    assert not report.is_clean()


def test_tc_a08_missing_parent(tmp_path):
    project = make_project(tmp_path, "p", [node("E5", ["E99"])])
    service = NotebookService()
    report = service.open_project(project)
    loaded = service.current_graph().get("E5")
    assert loaded.parent_ids == []
    assert [n.node_id for n in service.current_graph().roots()] == ["E5"]
    assert report.removed_links == [("E5", "E99")]
    assert report.roots == ["E5"]


def test_tc_a09_loop_in_files(tmp_path):
    service = NotebookService()
    service.create_project(tmp_path, "P1")
    graph = service.current_graph()
    loop = make_project(tmp_path, "loop", [node("E1", ["E2"]), node("E2", ["E1"])])
    with pytest.raises(CycleDetectedError):
        service.open_project(loop)
    assert service.current_graph() is graph
    assert service.current_graph().project_name == "P1"


def test_tc_a10_switch_project(tmp_path):
    p1 = make_project(tmp_path, "P1", [node("E001")])
    p2 = make_project(tmp_path, "P2", [node("E010"), node("E011", ["E010"])])
    service = NotebookService()
    service.open_project(p1)
    service.open_project(p2)
    graph = service.current_graph()
    assert graph.project_name == "P2"
    assert sorted(n.node_id for n in graph.all_nodes()) == ["E010", "E011"]
    with pytest.raises(NodeNotFoundError):
        graph.get("E001")


def test_tc_a11_same_node_id_twice(tmp_path):
    project = make_project(tmp_path, "p", [node("E001")])
    text = (project / "nodes" / "E001.md").read_text(encoding="utf-8")
    raw_file(project, "E002.md", text)
    service = NotebookService()
    report = service.open_project(project)
    assert [n.node_id for n in service.current_graph().all_nodes()] == ["E001"]
    assert [name for name, _ in report.skipped_files] == ["E002.md"]
    assert "E002" in report.reserved_ids


def test_extra_node_id_must_match_file_name(tmp_path):
    project = make_project(tmp_path, "p", [node("E001")])
    text = (project / "nodes" / "E001.md").read_text(encoding="utf-8")
    raw_file(project, "E007.md", text)
    service = NotebookService()
    report = service.open_project(project)
    assert [n.node_id for n in service.current_graph().all_nodes()] == ["E001"]
    assert [name for name, _ in report.skipped_files] == ["E007.md"]
    assert "E007" in report.reserved_ids
    assert service.current_graph().next_node_id() == "E008"


def test_extra_create_project_rejects_bad_name(tmp_path):
    service = NotebookService()
    for bad in ("", "   ", "a/b", "a\\b"):
        with pytest.raises(InvalidExperimentInputError):
            service.create_project(tmp_path, bad)
    assert list(tmp_path.iterdir()) == []
    with pytest.raises(NoOpenProjectError):
        service.current_graph()


def test_tc_a12_safe_git_friendly_save(tmp_path):
    repo = NodeStorageRepository.create_project(tmp_path, "p")
    item = node("E001", notes="hello")
    repo.save_node(item)
    path = tmp_path / "p" / "nodes" / "E001.md"
    first = path.read_text(encoding="utf-8")
    repo.save_node(item)
    assert path.read_text(encoding="utf-8") == first
    assert list((tmp_path / "p").rglob("*.tmp")) == []
    front = first.split("---\n")[1]
    assert list(yaml.safe_load(front).keys()) == KEY_ORDER
    assert yaml.safe_load(front)["schema_version"] == 1
    assert first.endswith("---\nhello")


def test_tc_a13_unknown_schema_version(tmp_path):
    project = make_project(tmp_path, "p", [node("E001"), node("E002", ["E001"])])
    path = project / "nodes" / "E002.md"
    path.write_text(path.read_text(encoding="utf-8").replace("schema_version: 1", "schema_version: 99"), encoding="utf-8")
    service = NotebookService()
    report = service.open_project(project)
    assert [n.node_id for n in service.current_graph().all_nodes()] == ["E001"]
    assert report.skipped_files[0][0] == "E002.md"
    assert "schema_version" in report.skipped_files[0][1]


def test_tc_a14_broken_file_keeps_its_id(tmp_path):
    project = make_project(tmp_path, "p", [node("E001"), node("E002", ["E001"])])
    raw_file(project, "E003.md", "---\n: bad: yaml: [\n---\n")
    service = NotebookService()
    report = service.open_project(project)
    assert "E003" in report.reserved_ids
    assert service.current_graph().next_node_id() == "E004"
