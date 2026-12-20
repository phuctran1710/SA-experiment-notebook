"""Project B acceptance tests TC-A01 through TC-E06."""

from copy import deepcopy
from pathlib import Path

import pytest
import yaml

from src.domain.errors import (
    CycleDetectedError, IneligibleMergeParentError, InvalidExperimentInputError,
    InvalidMetricError, InvalidSearchCriteriaError, InvalidStateTransitionError, MissingMetricError,
    NoOpenProjectError, NodeNotFoundError, ParametersLockedError, ProjectAlreadyExistsError,
    ProjectNotFoundError, StaleMergePreviewError, UnresolvedMergeConflictError,
)
from src.domain.models import ExperimentNode, Lineage, NodeStatus
from src.domain.repository import NodeStorageRepository
from src.domain.service import NotebookService

DONE = NodeStatus.COMPLETED
RUNNING = NodeStatus.IN_PROGRESS
PLANNED = NodeStatus.PLANNED
ABANDONED = NodeStatus.ABANDONED
PARENTS = ["E002", "E003"]
CHOICES = {"lr": "E002", "epochs": "E003"}


def record(service, title="Baseline", parameters=None, **metadata):
    fields = {"author": "", "code_file": "", "equation": "", "expected_outcome": "", "notes": ""}
    return service.record_experiment(title, list((parameters or {}).items()), **(fields | metadata))


def branch(service, parent_id, **overrides):
    return service.branch_experiment(parent_id, "Variant", list(overrides.items()), "", "", "", "", "")


def completed(service, title="Completed experiment", parameters=None):
    roots = service.current_graph().roots()
    if roots:
        node = service.branch_experiment(roots[0].node_id, title, [], "", "", "", "", "")
        node = service.update_experiment_parameters(node.node_id, list((parameters or {}).items()))
    else:
        node = record(service, title, parameters)
    service.start_experiment(node.node_id)
    service.record_metric(node.node_id, "accuracy", .9)
    return service.complete_experiment(node.node_id)


def file_snapshot(directory: Path) -> dict[str, bytes]:
    return {path.name: path.read_bytes() for path in (directory / "nodes").glob("*.md")}


def graph_snapshot(service):
    return deepcopy(service.current_graph().all_nodes())


def put_node(directory, node_id, parents=(), **kwargs):
    NodeStorageRepository(directory).save_node(ExperimentNode(node_id, node_id, parent_ids=list(parents), **kwargs))


def fail_save(*args):
    raise OSError("Injected storage failure")


def test_tc_a01_create_project(notebook):
    service, project = notebook
    assert yaml.safe_load((project / "project.yaml").read_text(encoding="utf-8")) == {"schema_version": 1, "name": "sandbox"}
    assert (project / "nodes").is_dir()
    assert service.current_graph().all_nodes() == []


def test_tc_a02_duplicate_project(notebook):
    service, project = notebook
    before = (project / "project.yaml").read_bytes()
    with pytest.raises(ProjectAlreadyExistsError):
        service.create_project(project.parent, project.name)
    assert (project / "project.yaml").read_bytes() == before


def test_tc_a03_invalid_open_preserves_project(notebook):
    service, project = notebook
    with pytest.raises(ProjectNotFoundError):
        service.open_project(project.parent)
    assert service.current_graph().project_name == "sandbox"


def test_tc_a04_roundtrip_metadata(notebook):
    service, project = notebook
    node = record(service, "Thí nghiệm", {"batch": [16, 32]}, author="Ánh", code_file="train.py",
                  equation=r"\alpha + \beta", expected_outcome="Increase accuracy", notes="Tiếng Việt, $x^2$\n")
    service.start_experiment(node.node_id)
    service.record_metric(node.node_id, "score", 0.8)
    expected = service.complete_experiment(node.node_id)
    service.open_project(project)
    assert service.current_graph().get(node.node_id) == expected


def test_tc_a05_restore_links(sample):
    service, project = sample
    service.open_project(project)
    graph = service.current_graph()
    assert graph.get("E001").child_ids == ["E002", "E003"]
    assert graph.get("E004").parent_ids == PARENTS


def test_tc_a06_reject_multiple_roots_on_open(sample):
    service, project = sample
    before = graph_snapshot(service)
    legacy = NodeStorageRepository.create_project(project.parent, "legacy").project_dir
    put_node(legacy, "E001")
    put_node(legacy, "E002")
    with pytest.raises(InvalidExperimentInputError, match="only one baseline"):
        service.open_project(legacy)
    assert graph_snapshot(service) == before


def test_tc_b09_second_baseline_rejected_without_writes(notebook):
    service, project = notebook
    root = record(service)
    before = graph_snapshot(service), file_snapshot(project)
    with pytest.raises(InvalidExperimentInputError, match="already has a baseline"):
        record(service, title="Second baseline")
    assert (graph_snapshot(service), file_snapshot(project)) == before
    assert [node.node_id for node in service.current_graph().roots()] == [root.node_id]


def test_tc_a07_skip_broken_yaml(sample):
    service, project = sample
    (project / "nodes" / "E019.md").write_text("---\na: [\n---\n", encoding="utf-8")
    report = service.open_project(project)
    assert len(report.loaded) == 4
    assert report.skipped_files[0][0] == "E019.md"


def test_tc_a08_report_missing_parent(notebook):
    service, project = notebook
    put_node(project, "E005", ["E099"])
    report = service.open_project(project)
    assert report.removed_links == [("E005", "E099")]
    assert report.roots == ["E005"]


def test_tc_a09_cycle_while_opening(notebook):
    service, project = notebook
    other = NodeStorageRepository.create_project(project.parent, "cyclic").project_dir
    put_node(other, "E001", ["E002"])
    put_node(other, "E002", ["E001"])
    with pytest.raises(CycleDetectedError):
        service.open_project(other)
    assert service.current_graph().project_name == "sandbox"


def test_tc_a10_switch_project(notebook):
    service, project = notebook
    record(service, "Only in first")
    other = NodeStorageRepository.create_project(project.parent, "second").project_dir
    put_node(other, "E010")
    service.open_project(other)
    assert [node.node_id for node in service.current_graph().all_nodes()] == ["E010"]


def test_tc_a11_duplicate_node_file(notebook):
    service, project = notebook
    node = record(service)
    nodes = project / "nodes"
    (nodes / "E008.md").write_bytes((nodes / f"{node.node_id}.md").read_bytes())
    report = service.open_project(project)
    assert report.loaded == [node.node_id]
    assert report.skipped_files == [("E008.md", "Duplicate experiment ID E001.")]


def test_tc_a12_deterministic_atomic_write(notebook):
    service, project = notebook
    node = record(service, parameters={"a": 1, "b": 2})
    repository = NodeStorageRepository(project)
    before = file_snapshot(project)
    repository.save_node(node)
    assert file_snapshot(project) == before
    assert not list((project / "nodes").glob("*.tmp"))
    header = yaml.safe_load(next(iter(before.values())).decode().split("---", 2)[1])
    assert list(header)[:5] == ["schema_version", "node_id", "title", "status", "created_at"]


def test_tc_a13_unknown_node_version(notebook):
    service, project = notebook
    record(service)
    path = project / "nodes" / "E001.md"
    path.write_text(path.read_text(encoding="utf-8").replace("schema_version: 1", "schema_version: 99"), encoding="utf-8")
    report = service.open_project(project)
    assert report.loaded == []
    assert report.skipped_files[0][0] == path.name


def test_tc_a14_reserve_id_of_skipped_file(notebook):
    service, project = notebook
    root = record(service)
    branch(service, root.node_id)
    broken = project / "nodes" / "E003.md"
    broken.write_bytes(b"broken data")
    report = service.open_project(project)
    assert report.reserved_ids == ["E003"]
    assert branch(service, root.node_id).node_id == "E004"
    assert broken.read_bytes() == b"broken data"


def test_tc_b01_record_baseline(notebook):
    service, project = notebook
    node = record(service, parameters={"lr": .01, "model": "cnn"})
    assert (node.status, node.executed_at, node.parent_ids, node.results) == (PLANNED, None, [], {})
    assert (project / "nodes" / f"{node.node_id}.md").exists()


def test_tc_b02_branch_completed_node(notebook):
    service, _ = notebook
    parent = completed(service, parameters={"lr": .01, "batch_size": 32})
    child = branch(service, parent.node_id, lr=.005)
    assert child.parameters == {"lr": .005, "batch_size": 32}
    assert (child.status, child.parent_ids, child.results, child.executed_at) == (PLANNED, [parent.node_id], {}, None)
    active_parent = service.current_graph().get(parent.node_id)
    assert active_parent.parameters == parent.parameters and active_parent.results == parent.results


def test_tc_b03_lock_completed_parameters(notebook):
    service, project = notebook
    node = completed(service, parameters={"lr": .01})
    before = file_snapshot(project)
    with pytest.raises(ParametersLockedError):
        service.update_experiment_parameters(node.node_id, [("lr", .02)])
    assert service.current_graph().get(node.node_id).parameters == node.parameters
    assert file_snapshot(project) == before


def test_tc_b04_missing_branch_parent(notebook):
    service, project = notebook
    with pytest.raises(NodeNotFoundError):
        branch(service, "E099")
    assert not file_snapshot(project)


def test_tc_b05_duplicate_trimmed_names(notebook):
    service, project = notebook
    with pytest.raises(InvalidExperimentInputError):
        service.record_experiment("Example", [("lr", .01), (" lr ", .02)], "", "", "", "", "")
    assert not file_snapshot(project)


def test_tc_b06_failed_branch_is_not_published(notebook, monkeypatch):
    service, project = notebook
    parent = record(service)
    before = graph_snapshot(service), file_snapshot(project)
    monkeypatch.setattr(NodeStorageRepository, "save_node", fail_save)
    with pytest.raises(OSError):
        branch(service, parent.node_id)
    assert (graph_snapshot(service), file_snapshot(project)) == before


def test_tc_b07_branch_parameters_independent(notebook):
    service, _ = notebook
    parent = record(service, parameters={"options": [1, 2]})
    child = branch(service, parent.node_id)
    service.update_experiment_parameters(child.node_id, [("options", [3])])
    assert service.current_graph().get(parent.node_id).parameters == {"options": [1, 2]}


def test_tc_b08_branch_survives_reopen(notebook):
    service, project = notebook
    parent = record(service)
    child = service.branch_experiment(parent.node_id, "Variant", [], "Ánh", "job.py", r"\alpha", "Improve", "$x^2$\n")
    service.open_project(project)
    assert service.current_graph().get(child.node_id) == child
    assert service.current_graph().get(parent.node_id).child_ids == [child.node_id]


def test_tc_c01_preview_is_read_only(sample):
    service, project = sample
    before = graph_snapshot(service), file_snapshot(project)
    _, inherited, conflicts = service.preview_merge(PARENTS)
    assert inherited == {"model": "cnn", "batch_size": 64}
    assert conflicts == {"lr": [("E002", .001), ("E003", .01)], "epochs": [("E002", 20), ("E003", 50)]}
    assert (graph_snapshot(service), file_snapshot(project)) == before


def test_tc_c02_merge_selected_parameters(sample):
    service, project = sample
    before = file_snapshot(project)
    revision, *_ = service.preview_merge(PARENTS)
    node = service.merge_experiments(revision, PARENTS, "New merge", CHOICES)
    assert node.parameters == {"model": "cnn", "batch_size": 64, "lr": .001, "epochs": 50}
    assert (node.status, node.parent_ids, node.results, node.executed_at) == (PLANNED, PARENTS, {}, None)
    assert len(file_snapshot(project)) == len(before) + 1
    assert all(file_snapshot(project)[name] == data for name, data in before.items())
    assert all(node.node_id in service.current_graph().get(parent).child_ids for parent in PARENTS)


def test_tc_c03_merge_without_conflicts(notebook):
    service, _ = notebook
    ids = [completed(service, parameters={"x": 1}).node_id for _ in range(2)]
    revision, parameters, conflicts = service.preview_merge(ids)
    assert parameters == {"x": 1} and not conflicts
    assert service.merge_experiments(revision, ids, "Matching parents", {}).parameters == {"x": 1}


def test_tc_c04_omitted_parameter_not_conflict(notebook):
    service, _ = notebook
    first = completed(service, parameters={"dropout": .2})
    second = completed(service)
    third = completed(service, parameters={"dropout": .3})
    assert service.preview_merge([first.node_id, second.node_id])[1:] == ({"dropout": .2}, {})
    assert service.preview_merge([first.node_id, second.node_id, third.node_id])[1:] == (
        {}, {"dropout": [(first.node_id, .2), (third.node_id, .3)]},
    )


def test_tc_c05_preview_without_project():
    with pytest.raises(NoOpenProjectError):
        NotebookService().preview_merge(PARENTS)


@pytest.mark.parametrize("parents", [["E002"], ["E002", "E002"]])
def test_tc_c06_preview_requires_distinct_parents(sample, parents):
    service, _ = sample
    with pytest.raises(InvalidExperimentInputError):
        service.preview_merge(parents)


def test_tc_c07_parent_outside_project(sample):
    service, project = sample
    other = NodeStorageRepository.create_project(project.parent, "other").project_dir
    put_node(other, "E099", status=DONE, results={"score": 1.0})
    before = file_snapshot(project)
    with pytest.raises(NodeNotFoundError):
        service.preview_merge(["E002", "E099"])
    assert file_snapshot(project) == before


@pytest.mark.parametrize("choices", [{"lr": "E002"}, {"lr": "E002", "epochs": "E999"}])
def test_tc_c08_unresolved_merge_conflict(sample, monkeypatch, choices):
    service, project = sample
    before = graph_snapshot(service), file_snapshot(project)
    revision, *_ = service.preview_merge(PARENTS)

    def unexpected_save(*args):
        pytest.fail("Unresolved merge attempted persistence")

    monkeypatch.setattr(NodeStorageRepository, "save_node", unexpected_save)
    with pytest.raises(UnresolvedMergeConflictError) as error:
        service.merge_experiments(revision, PARENTS, "Unresolved", choices)
    assert error.value.unresolved_keys == ["epochs"]
    assert (graph_snapshot(service), file_snapshot(project)) == before


def test_tc_c09_reject_live_cycle(sample):
    service, _ = sample
    before = graph_snapshot(service)
    with pytest.raises(CycleDetectedError):
        service.current_graph().add_edge("E004", "E001")
    assert graph_snapshot(service) == before


def test_tc_c10_merge_save_error_is_atomic(sample, monkeypatch):
    service, project = sample
    revision, *_ = service.preview_merge(PARENTS)
    before = graph_snapshot(service), file_snapshot(project)
    monkeypatch.setattr(NodeStorageRepository, "save_node", fail_save)
    with pytest.raises(OSError):
        service.merge_experiments(revision, PARENTS, "Failed", CHOICES)
    assert (graph_snapshot(service), file_snapshot(project)) == before


@pytest.mark.parametrize("status", [PLANNED, RUNNING, ABANDONED])
def test_tc_c11_parent_must_be_completed(sample, status):
    service, project = sample
    parent = branch(service, "E001").node_id
    if status == RUNNING:
        service.start_experiment(parent)
    elif status == ABANDONED:
        service.abandon_experiment(parent)
    before = graph_snapshot(service), file_snapshot(project)
    revision, *_ = service.preview_merge(PARENTS)
    operations = [
        lambda: service.preview_merge(["E002", parent]),
        lambda: service.merge_experiments(revision, ["E002", parent], "Ineligible", {}),
    ]
    for operation in operations:
        with pytest.raises(IneligibleMergeParentError) as error:
            operation()
        assert error.value.parent_ids == [parent]
    assert (graph_snapshot(service), file_snapshot(project)) == before


@pytest.mark.parametrize("switch_back", [False, True])
def test_tc_c12_reject_stale_project_revision(sample, switch_back):
    service, project = sample
    revision, *_ = service.preview_merge(PARENTS)
    other = NodeStorageRepository.create_project(project.parent, "other").project_dir
    put_node(other, "E001", status=DONE, results={"score": 1.0})
    for parent in PARENTS:
        put_node(other, parent, parents=["E001"], status=DONE, results={"score": 1.0})
    service.open_project(other)
    if switch_back:
        service.open_project(project)
    before = file_snapshot(project), file_snapshot(other)
    with pytest.raises(StaleMergePreviewError):
        service.merge_experiments(revision, PARENTS, "Stale", CHOICES)
    assert (file_snapshot(project), file_snapshot(other)) == before


def test_tc_c13_failed_open_does_not_expire_preview(sample):
    service, project = sample
    revision, *_ = service.preview_merge(PARENTS)
    with pytest.raises(ProjectNotFoundError):
        service.open_project(project.parent)
    node = service.merge_experiments(revision, PARENTS, "Valid preview", CHOICES)
    assert node.parent_ids == PARENTS


def test_tc_c14_merge_links_survive_reopen(sample):
    service, project = sample
    revision, *_ = service.preview_merge(PARENTS)
    node = service.merge_experiments(revision, PARENTS, "Persisted", CHOICES)
    saved_file = (project / "nodes" / f"{node.node_id}.md").read_text(encoding="utf-8")
    assert "parent_ids:" in saved_file and "child_ids:" not in saved_file
    service.open_project(project)
    assert service.current_graph().get(node.node_id) == node
    assert all(node.node_id in service.current_graph().get(parent).child_ids for parent in PARENTS)


def test_tc_d01_start_planned(notebook):
    service, _ = notebook
    assert service.start_experiment(record(service).node_id).status == RUNNING


def test_tc_d02_record_metric(notebook):
    service, _ = notebook
    node = service.start_experiment(record(service).node_id)
    result = service.record_metric(node.node_id, "accuracy", .95)
    assert result.results == {"accuracy": .95} and result.status == RUNNING


def test_tc_d03_complete_with_metric(notebook):
    service, _ = notebook
    node = completed(service)
    assert node.status == DONE and node.executed_at is not None
    with pytest.raises(InvalidStateTransitionError):
        service.complete_experiment(node.node_id)
    assert service.current_graph().get(node.node_id).executed_at == node.executed_at


def test_tc_d04_metric_required_to_complete(notebook):
    service, project = notebook
    node = service.start_experiment(record(service).node_id)
    before = file_snapshot(project)
    with pytest.raises(MissingMetricError):
        service.complete_experiment(node.node_id)
    assert service.current_graph().get(node.node_id) == node
    assert file_snapshot(project) == before


def test_tc_d05_abandon_running_preserves_metrics(notebook):
    service, _ = notebook
    node = service.start_experiment(record(service).node_id)
    service.record_metric(node.node_id, "accuracy", .91)
    result = service.abandon_experiment(node.node_id)
    assert result.status == ABANDONED and result.results == {"accuracy": .91}


def test_tc_d06_final_states_cannot_start(notebook):
    service, _ = notebook
    abandoned = service.abandon_experiment(record(service).node_id)
    done = completed(service)
    for node in (abandoned, done):
        before = deepcopy(service.current_graph().get(node.node_id))
        with pytest.raises(InvalidStateTransitionError):
            service.start_experiment(node.node_id)
        assert service.current_graph().get(node.node_id) == before


def test_tc_d07_filter_status(sample):
    service, _ = sample
    assert [node.node_id for node in service.search_experiments(status=DONE)] == ["E001", "E002", "E003"]


def test_tc_d08_numeric_range_includes_endpoint(notebook):
    service, _ = notebook
    first = record(service, parameters={"learning_rate": .01})
    branch(service, first.node_id, learning_rate=.1)
    assert [node.node_id for node in service.search_experiments(parameter_name="learning_rate", min_value=.001, max_value=.01)] == [first.node_id]


def test_tc_d09_filter_metric_threshold(notebook):
    service, _ = notebook
    node = service.start_experiment(record(service).node_id)
    service.record_metric(node.node_id, "accuracy", .95)
    branch(service, node.node_id)
    assert [item.node_id for item in service.search_experiments(metric_name="accuracy", threshold=.95)] == [node.node_id]


def test_tc_d10_keyword_is_case_insensitive(notebook):
    service, _ = notebook
    first = record(service, notes="Train a CNN model")
    service.branch_experiment(first.node_id, "Variant", [], "", "", "", "", "Baseline")
    assert [node.node_id for node in service.search_experiments(keyword="cnn")] == [first.node_id]


def test_tc_d11_combine_filters(sample):
    service, _ = sample
    matching = service.search_experiments(status=DONE, parameter_name="lr", max_value=.005)
    assert [node.node_id for node in matching] == ["E002"]


def test_tc_d12_abandon_planned_without_timestamp(notebook):
    service, _ = notebook
    result = service.abandon_experiment(record(service).node_id)
    assert (result.status, result.results, result.executed_at) == (ABANDONED, {}, None)


def test_tc_d13_update_metric(notebook):
    service, _ = notebook
    node = service.start_experiment(record(service).node_id)
    service.record_metric(node.node_id, "accuracy", .95)
    assert service.record_metric(node.node_id, "accuracy", .98).results == {"accuracy": .98}


def test_tc_d15_invalid_range_and_missing_filter_name(sample):
    service, _ = sample
    with pytest.raises(InvalidSearchCriteriaError):
        service.search_experiments(parameter_name="lr", min_value=1, max_value=0)
    with pytest.raises(InvalidSearchCriteriaError):
        service.search_experiments(threshold=.95)


def test_tc_d14_invalid_metric_name_and_value(notebook):
    service, _ = notebook
    node = service.start_experiment(record(service).node_id)
    for name, value in [("", 1), ("accuracy", float("nan")), ("accuracy", True)]:
        with pytest.raises(InvalidMetricError):
            service.record_metric(node.node_id, name, value)
    assert service.current_graph().get(node.node_id).results == {}


def test_tc_e01_merged_node_lineage(sample):
    service, _ = sample
    assert service.get_lineage("E004") == Lineage("E004", ["E002", "E003", "E001"], [])


def test_tc_e02_shared_descendant_reported_once(sample):
    service, _ = sample
    assert service.get_lineage("E001") == Lineage("E001", [], ["E002", "E003", "E004"])


def test_tc_e03_lineage_excludes_other_projects(sample, resnet_project):
    service, _ = sample
    with pytest.raises(NodeNotFoundError):
        service.get_lineage("E005")
    service.open_project(resnet_project)
    assert service.get_lineage("E005") == Lineage("E005", [], ["E006"])
    with pytest.raises(NodeNotFoundError):
        service.get_lineage("E001")


def test_tc_e04_unknown_lineage_node(sample):
    service, _ = sample
    with pytest.raises(NodeNotFoundError):
        service.get_lineage("E099")


def test_tc_e05_lineage_is_read_only_and_reopens(sample):
    service, project = sample
    before = graph_snapshot(service), file_snapshot(project)
    lineage = service.get_lineage("E004")
    assert (graph_snapshot(service), file_snapshot(project)) == before
    service.open_project(project)
    assert service.get_lineage("E004") == lineage


def test_tc_e06_abandoned_node_participates_in_lineage(resnet_project):
    service = NotebookService()
    service.open_project(resnet_project)
    assert service.current_graph().get("E006").status == ABANDONED
    assert "E006" in service.get_lineage("E005").descendant_ids
