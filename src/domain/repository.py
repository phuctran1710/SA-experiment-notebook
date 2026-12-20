"""Project and experiment persistence through Markdown/YAML."""

from __future__ import annotations

from datetime import datetime
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any

import yaml

from .errors import InvalidExperimentInputError, InvalidNodeFileError, ProjectAlreadyExistsError, ProjectNotFoundError
from .graph import _NODE_ID
from .models import ExperimentNode, LoadReport, NodeStatus, _finite_number, _valid_value

_METADATA_FIELDS = ("author", "code_file", "equation", "expected_outcome")


class NodeStorageRepository:
    """UC-01/UC-02/UC-03/UC-04: Read and write one project folder."""

    def __init__(self, project_dir: Path) -> None:
        self.project_dir = project_dir

    @staticmethod
    def create_project(parent_dir: Path, name: str) -> NodeStorageRepository:
        """UC-01: Create a project and its experiment folder."""
        name = name.strip()
        if not name or name in {".", ".."} or any(char in name for char in '/\\<>:"|?*'):
            raise InvalidExperimentInputError("Enter a valid project folder name.")
        project_dir = (parent_dir / name).resolve()
        try:
            project_dir.mkdir()
        except FileExistsError as exc:
            raise ProjectAlreadyExistsError(f'A folder named "{name}" already exists.') from exc

        repository = NodeStorageRepository(project_dir)
        nodes_dir = project_dir / "nodes"
        try:
            nodes_dir.mkdir()
            repository._safe_write(project_dir / "project.yaml", yaml.safe_dump(
                {"schema_version": 1, "name": name}, sort_keys=False, allow_unicode=True,
            ))
        except OSError:
            if nodes_dir.is_dir():
                nodes_dir.rmdir()
            project_dir.rmdir()
            raise
        return repository

    @staticmethod
    def open_project(project_dir: Path) -> NodeStorageRepository:
        """UC-01: Open a directory only if it has readable project metadata."""
        repository = NodeStorageRepository(project_dir.resolve())
        repository.project_name()
        return repository

    def project_name(self) -> str:
        """UC-01: Read the name of this project."""
        path = self.project_dir / "project.yaml"
        try:
            metadata = yaml.safe_load(path.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeError, yaml.YAMLError) as exc:
            raise ProjectNotFoundError(f"No readable project.yaml in {self.project_dir}.") from exc
        if (not isinstance(metadata, dict) or type(metadata.get("schema_version")) is not int
                or metadata["schema_version"] != 1 or not isinstance(metadata.get("name"), str)
                or not metadata["name"].strip()):
            raise ProjectNotFoundError(f"Invalid project metadata in {self.project_dir}.")
        return metadata["name"]

    def save_node(self, node: ExperimentNode) -> None:
        """UC-02/UC-03/UC-04: Replace a node file atomically."""
        if not _NODE_ID.fullmatch(node.node_id):
            raise InvalidNodeFileError("Invalid experiment ID for a node file.")
        self._safe_write(self.project_dir / "nodes" / f"{node.node_id}.md", self._render_file(node))

    def load_all(self, report: LoadReport) -> list[ExperimentNode]:
        """UC-01: Load valid experiments and report unreadable node files."""
        loaded: dict[str, ExperimentNode] = {}
        reserved = set(report.reserved_ids)
        for path in sorted((self.project_dir / "nodes").glob("*.md")):
            try:
                node = self._parse_file(path)
                if node.node_id in loaded:
                    raise InvalidNodeFileError(f"Duplicate experiment ID {node.node_id}.")
                if node.node_id != path.stem:
                    raise InvalidNodeFileError("The node ID does not match its filename.")
            except (InvalidNodeFileError, OSError, UnicodeError, yaml.YAMLError) as exc:
                report.skipped_files.append((path.name, str(exc)))
                if _NODE_ID.fullmatch(path.stem):
                    reserved.add(path.stem)
            else:
                loaded[node.node_id] = node
        report.loaded[:] = list(loaded)
        report.reserved_ids[:] = sorted(reserved - loaded.keys())
        return list(loaded.values())

    def _parse_file(self, path: Path) -> ExperimentNode:
        lines = path.read_text(encoding="utf-8-sig").splitlines(keepends=True)
        if not lines or lines[0].strip() != "---":
            raise InvalidNodeFileError("Missing YAML frontmatter.")
        boundary = next((i for i, line in enumerate(lines[1:], 1) if line.strip() == "---"), None)
        if boundary is None:
            raise InvalidNodeFileError("Unterminated YAML frontmatter.")
        data = yaml.safe_load("".join(lines[1:boundary]))
        if not isinstance(data, dict) or type(data.get("schema_version")) is not int or data["schema_version"] != 1:
            raise InvalidNodeFileError("Unknown or missing schema version.")
        try:
            node_id = data["node_id"]
            title = data["title"]
            status = NodeStatus(data["status"])
            created_at = _read_date(data["created_at"])
            executed_at = _read_date(data["executed_at"]) if data.get("executed_at") is not None else None
            parents = data["parent_ids"]
            parameters = data["parameters"]
            results = data["results"]
            metadata = {key: data.get(key) or "" for key in _METADATA_FIELDS}
            if (not isinstance(node_id, str) or not _NODE_ID.fullmatch(node_id)
                    or not isinstance(title, str) or not title.strip()
                    or not isinstance(parents, list)
                    or not all(isinstance(item, str) and _NODE_ID.fullmatch(item) for item in parents)
                    or not isinstance(parameters, dict) or not _valid_value(parameters)
                    or not isinstance(results, dict)
                    or not all(isinstance(key, str) and key.strip() and _finite_number(value)
                               for key, value in results.items())
                    or not all(isinstance(value, str) for value in metadata.values())):
                raise ValueError("Unexpected node field value.")
        except (KeyError, TypeError, ValueError) as exc:
            raise InvalidNodeFileError(f"Invalid node metadata: {exc}") from exc
        return ExperimentNode(
            node_id=node_id, title=title, status=status, created_at=created_at, executed_at=executed_at,
            parent_ids=parents, parameters=parameters, results=results,
            notes="".join(lines[boundary + 1:]), **metadata,
        )

    def _render_file(self, node: ExperimentNode) -> str:
        fields: dict[str, Any] = {
            "schema_version": 1,
            "node_id": node.node_id,
            "title": node.title,
            "status": node.status.value,
            "created_at": node.created_at.isoformat(),
            "executed_at": node.executed_at.isoformat() if node.executed_at else None,
            "author": node.author,
            "code_file": node.code_file,
            "equation": node.equation,
            "expected_outcome": node.expected_outcome,
            "parent_ids": node.parent_ids,
            "parameters": node.parameters,
            "results": node.results,
        }
        return "---\n" + yaml.safe_dump(fields, sort_keys=False, allow_unicode=True) + "---\n" + node.notes

    def _safe_write(self, path: Path, text: str) -> None:
        temporary = None
        try:
            with NamedTemporaryFile(
                mode="w", encoding="utf-8", newline="\n", dir=path.parent, suffix=".tmp", delete=False,
            ) as stream:
                temporary = Path(stream.name)
                stream.write(text)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)


def _read_date(value: object) -> datetime:
    if isinstance(value, datetime):
        return value
    if isinstance(value, str):
        return datetime.fromisoformat(value)
    raise ValueError("Expected an ISO 8601 timestamp.")
