"""Part D lifecycle, persistence and search tests (TC-D01 through TC-D15)."""
import copy
from datetime import datetime

import pytest

from src.domain.errors import (
    InvalidMetricError,
    InvalidSearchCriteriaError,
    InvalidStateTransitionError,
    MissingMetricError,
    NoOpenProjectError,
    NodeNotFoundError,
    ParametersLockedError,
)
from src.domain.graph import ExperimentGraph
from src.domain.node import ExperimentNode, NodeStatus
from src.domain.report import LoadReport
from src.domain.repository import NodeStorageRepository
from src.domain.search import GraphSearchEngine
from src.domain.service import NotebookService


@pytest.fixture
def service(tmp_path):
    service = NotebookService()
    service.create_project(tmp_path, "part-d")
    node = ExperimentNode("E001", "Baseline", parameters={"learning_rate": 0.01})
    service._repository.save_node(node)
    service._graph = ExperimentGraph.from_nodes("part-d", [node], LoadReport())
    return service


def _graph(*nodes):
    for node in nodes[1:]:
        node.parent_ids = [nodes[0].node_id]
    return ExperimentGraph.from_nodes("search", list(nodes), LoadReport())


def _reloaded(service):
    report = LoadReport()
    return service._repository.load_all(report)[0]


def test_tc_d01_start_planned(service):
    old_graph = service.current_graph()
    node = service.start_experiment("E001")
    assert node.status is NodeStatus.IN_PROGRESS
    assert old_graph.get("E001").status is NodeStatus.PLANNED
    assert service.current_graph().get("E001") is node
    assert _reloaded(service).status is NodeStatus.IN_PROGRESS


def test_tc_d02_record_metric(service):
    service.current_graph().get("E001").status = NodeStatus.IN_PROGRESS
    node = service.record_metric("E001", "accuracy", 0.95)
    assert node.status is NodeStatus.IN_PROGRESS
    assert node.results == {"accuracy": 0.95}
    assert _reloaded(service).results == node.results


def test_tc_d03_complete_with_metric(service):
    original = service.current_graph().get("E001")
    original.status = NodeStatus.IN_PROGRESS
    original.results = {"accuracy": 0.95}
    before = datetime.now()
    node = service.complete_experiment("E001")
    assert node.status is NodeStatus.COMPLETED
    assert before <= node.executed_at <= datetime.now()
    assert original.executed_at is None
    assert _reloaded(service).executed_at == node.executed_at
    snapshot = copy.deepcopy(node)
    with pytest.raises(InvalidStateTransitionError):
        service.complete_experiment("E001")
    assert service.current_graph().get("E001") == snapshot


def test_tc_d04_reject_completion_without_metric(service):
    graph = service.current_graph()
    node = graph.get("E001")
    node.status = NodeStatus.IN_PROGRESS
    snapshot = copy.deepcopy(node)
    with pytest.raises(MissingMetricError):
        service.complete_experiment("E001")
    assert service.current_graph() is graph
    assert node == snapshot
    assert node.status is NodeStatus.IN_PROGRESS
    assert node.executed_at is None


def test_tc_d05_abandon_running(service):
    original = service.current_graph().get("E001")
    original.status = NodeStatus.IN_PROGRESS
    original.results = {"accuracy": 0.95}
    node = service.abandon_experiment("E001")
    assert node.status is NodeStatus.ABANDONED
    assert node.results == {"accuracy": 0.95}
    assert node.executed_at is None
    assert _reloaded(service).status is NodeStatus.ABANDONED


@pytest.mark.parametrize("status", [NodeStatus.COMPLETED, NodeStatus.ABANDONED])
def test_tc_d06_final_states_locked(status):
    node = ExperimentNode("E001", "Final", status=status, results={"accuracy": 0.95})
    snapshot = copy.deepcopy(node)
    for operation in (node.start, node.complete, node.abandon):
        with pytest.raises(InvalidStateTransitionError):
            operation()
        assert node == snapshot
    with pytest.raises(InvalidStateTransitionError):
        node.record_metric("accuracy", 0.99)
    with pytest.raises(ParametersLockedError):
        node.update_parameters({"learning_rate": 0.1})
    assert node == snapshot


def test_tc_d07_filter_status(service):
    first = service.current_graph().get("E001")
    first.status = NodeStatus.COMPLETED
    second = ExperimentNode("E002", "Planned")
    service._graph = _graph(first, second)
    assert service.search_experiments(status=NodeStatus.COMPLETED) == [first]
    assert service.search_experiments(status=NodeStatus.ABANDONED) == []


@pytest.mark.parametrize("bounds", [
    {"parameter_min": 0.001, "parameter_max": 0.01},
    {"parameter_max": 0.01},
    {"parameter_min": 0.01, "parameter_max": 0.01},
])
def test_tc_d08_parameter_range(bounds):
    nodes = [
        ExperimentNode("E001", "Match", parameters={"learning_rate": 0.01}),
        ExperimentNode("E002", "Too large", parameters={"learning_rate": 0.1}),
    ]
    for index, value in enumerate(["0.01", True, None, float("nan"), float("inf"), float("-inf")], 3):
        nodes.append(ExperimentNode(f"E{index:03}", "Invalid", parameters={"learning_rate": value}))
    nodes.append(ExperimentNode("E009", "Missing"))
    graph = _graph(*nodes)
    snapshot = copy.deepcopy(graph.all_nodes())
    assert GraphSearchEngine.search(graph, parameter_name="learning_rate", **bounds) == [nodes[0]]
    assert graph.all_nodes() == snapshot
    assert GraphSearchEngine.search(graph, parameter_name="learning_rate", parameter_min=0.1) == [nodes[1]]


def test_tc_d09_metric_threshold():
    first = ExperimentNode("E001", "Match", results={"accuracy": 0.95})
    nodes = [first, ExperimentNode("E002", "Missing")]
    for index, value in enumerate([0.94, "0.99", True, float("nan"), float("inf"), float("-inf")], 3):
        nodes.append(ExperimentNode(f"E{index:03}", "Excluded", results={"accuracy": value}))
    assert GraphSearchEngine.search(_graph(*nodes), metric_name="accuracy", threshold=0.95) == [first]


def test_tc_d10_notes_keyword():
    first = ExperimentNode("E001", "Match", notes="CNN model")
    second = ExperimentNode("E002", "Baseline")
    assert GraphSearchEngine.search(_graph(first, second), keyword="cnn") == [first]


def test_tc_d11_combine_filters():
    first = ExperimentNode("E001", "Match", status=NodeStatus.COMPLETED, notes="CNN model",
                           parameters={"lr": 0.01}, results={"accuracy": 0.95})
    second = ExperimentNode("E002", "No keyword", status=NodeStatus.COMPLETED,
                            parameters={"lr": 0.01}, results={"accuracy": 0.95})
    third = copy.deepcopy(first)
    third.node_id = "E003"
    third.status = NodeStatus.IN_PROGRESS
    fourth = copy.deepcopy(first)
    fourth.node_id = "E004"
    fourth.parameters = {"lr": 0.1}
    fifth = copy.deepcopy(first)
    fifth.node_id = "E005"
    fifth.results = {"accuracy": 0.9}
    graph = _graph(first, second, third, fourth, fifth)
    assert GraphSearchEngine.search(
        graph, status=NodeStatus.COMPLETED, keyword="cnn",
        parameter_name="lr", parameter_max=0.01, metric_name="accuracy", threshold=0.95,
    ) == [first]


def test_tc_d12_abandon_planned(service):
    node = service.abandon_experiment("E001")
    assert node.status is NodeStatus.ABANDONED
    assert node.results == {}
    assert node.executed_at is None
    assert _reloaded(service).status is NodeStatus.ABANDONED


def test_tc_d13_replace_metric(service):
    node = service.current_graph().get("E001")
    node.status = NodeStatus.IN_PROGRESS
    node.results = {"accuracy": 0.95, "loss": 0.1}
    updated = service.record_metric("E001", "accuracy", 0.98)
    assert updated.results == {"accuracy": 0.98, "loss": 0.1}
    assert updated.status is NodeStatus.IN_PROGRESS
    assert _reloaded(service).results == updated.results


@pytest.mark.parametrize("name,value", [
    ("", 0.95), ("  ", 0.95), (None, 0.95),
    ("accuracy", "0.95"), ("accuracy", None), ("accuracy", True),
    ("accuracy", float("nan")), ("accuracy", float("inf")),
    ("accuracy", float("-inf")),
])
def test_tc_d14_invalid_metric(service, name, value):
    graph = service.current_graph()
    node = graph.get("E001")
    node.status = NodeStatus.IN_PROGRESS
    node.results = {"loss": 0.1}
    snapshot = copy.deepcopy(node)
    with pytest.raises(InvalidMetricError):
        service.record_metric("E001", name, value)
    assert service.current_graph() is graph
    assert node == snapshot


@pytest.mark.parametrize("criteria", [
    {}, {"keyword": "  "},
    {"parameter_name": "lr"}, {"parameter_min": 0},
    {"parameter_name": " ", "parameter_max": 1},
    {"parameter_name": "lr", "parameter_min": 1, "parameter_max": 0},
    {"metric_name": "accuracy"}, {"threshold": 0.95},
    {"metric_name": " ", "threshold": 0.95},
    {"parameter_name": "lr", "parameter_min": float("nan")},
    {"parameter_name": "lr", "parameter_max": float("inf")},
    {"metric_name": "accuracy", "threshold": float("-inf")},
    {"metric_name": "accuracy", "threshold": "0.95"},
    {"parameter_name": "lr", "parameter_min": True},
    {"status": "COMPLETED"}, {"keyword": 123},
])
def test_tc_d15_invalid_search(service, criteria):
    graph = service.current_graph()
    snapshot = copy.deepcopy(graph.all_nodes())
    with pytest.raises(InvalidSearchCriteriaError):
        service.search_experiments(**criteria)
    assert service.current_graph() is graph
    assert graph.all_nodes() == snapshot


@pytest.mark.parametrize("method,args", [
    ("start_experiment", ("E001",)), ("record_metric", ("E001", "accuracy", 0.95)),
    ("complete_experiment", ("E001",)), ("abandon_experiment", ("E001",)),
    ("search_experiments", ()),
])
def test_service_requires_open_project(method, args):
    with pytest.raises(NoOpenProjectError):
        getattr(NotebookService(), method)(*args)


@pytest.mark.parametrize("method,args", [
    ("start_experiment", ("missing",)), ("record_metric", ("missing", "accuracy", 0.95)),
    ("complete_experiment", ("missing",)), ("abandon_experiment", ("missing",)),
])
def test_service_rejects_unknown_node(service, method, args):
    with pytest.raises(NodeNotFoundError):
        getattr(service, method)(*args)


@pytest.mark.parametrize("method,args,status,results", [
    ("start_experiment", ("E001",), NodeStatus.PLANNED, {}),
    ("record_metric", ("E001", "accuracy", 0.95), NodeStatus.IN_PROGRESS, {}),
    ("complete_experiment", ("E001",), NodeStatus.IN_PROGRESS, {"accuracy": 0.95}),
    ("abandon_experiment", ("E001",), NodeStatus.IN_PROGRESS, {"accuracy": 0.95}),
])
def test_save_failure_keeps_graph_and_file(service, monkeypatch, tmp_path, method, args, status, results):
    graph = service.current_graph()
    node = graph.get("E001")
    node.status = status
    node.results = results
    service._repository.save_node(node)
    snapshot = copy.deepcopy(node)
    path = tmp_path / "part-d" / "nodes" / "E001.md"
    saved = path.read_bytes()

    def fail_save(repository, node):
        raise OSError("Simulated save failure")

    monkeypatch.setattr(NodeStorageRepository, "save_node", fail_save)
    with pytest.raises(OSError, match="Simulated"):
        getattr(service, method)(*args)
    assert service.current_graph() is graph
    assert node == snapshot
    assert path.read_bytes() == saved


@pytest.mark.parametrize("status,method,args", [
    (NodeStatus.IN_PROGRESS, "start", ()),
    (NodeStatus.PLANNED, "record_metric", ("accuracy", 0.95)),
    (NodeStatus.PLANNED, "complete", ()),
])
def test_lifecycle_rejects_wrong_nonfinal_state(status, method, args):
    node = ExperimentNode("E001", "Experiment", status=status)
    snapshot = copy.deepcopy(node)
    with pytest.raises(InvalidStateTransitionError):
        getattr(node, method)(*args)
    assert node == snapshot
