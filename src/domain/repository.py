"""NodeStorageRepository: the only class that reads or writes files."""
from __future__ import annotations

import math
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any

import yaml

from .errors import InvalidNodeFileError, ProjectAlreadyExistsError, ProjectNotFoundError
from .node import ExperimentNode, NodeStatus
from .report import LoadReport

SCHEMA_VERSION = 1
_REQUIRED_KEYS = ("schema_version", "node_id", "title", "status", "created_at", "parent_ids", "parameters", "results")
_OPTIONAL_TEXT_KEYS = ("author", "code_file", "equation", "expected_outcome")
_SAFE_ID = re.compile(r"^[A-Za-z0-9_-]+$")


class NodeStorageRepository:
    def __init__(self, project_dir: Path):
        self.project_dir = Path(project_dir)

    # Part A
    @staticmethod
    def create_project(parent_dir: Path, name: str) -> NodeStorageRepository:
        """UC-01: Create <parent_dir>/<name>/ with project.yaml and nodes/."""
        project_dir = Path(parent_dir) / name
        if project_dir.exists():
            raise ProjectAlreadyExistsError(str(project_dir))
        (project_dir / "nodes").mkdir(parents=True)
        repo = NodeStorageRepository(project_dir)
        text = yaml.safe_dump({"schema_version": SCHEMA_VERSION, "name": name}, sort_keys=False, allow_unicode=True)
        repo._safe_write(project_dir / "project.yaml", text)
        return repo

    # Part A
    @staticmethod
    def open_project(project_dir: Path) -> NodeStorageRepository:
        """UC-01: Open an existing project folder (it must contain project.yaml)."""
        project_dir = Path(project_dir)
        if not (project_dir / "project.yaml").is_file():
            raise ProjectNotFoundError(str(project_dir))
        return NodeStorageRepository(project_dir)

    # Part A
    def project_name(self) -> str:
        """UC-01: Return the project name from project.yaml (folder name if unreadable)."""
        try:
            data = yaml.safe_load((self.project_dir / "project.yaml").read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, yaml.YAMLError):
            return self.project_dir.name
        if isinstance(data, dict) and isinstance(data.get("name"), str) and data["name"].strip():
            return data["name"]
        return self.project_dir.name

    # Part A
    def save_node(self, node: ExperimentNode) -> None:
        """UC-01: Save one node as nodes/<node_id>.md (safe write, fixed key order)."""
        nodes_dir = self.project_dir / "nodes"
        nodes_dir.mkdir(parents=True, exist_ok=True)
        self._safe_write(nodes_dir / f"{node.node_id}.md", self._render_file(node))

    # Part A
    def load_all(self, report: LoadReport) -> list[ExperimentNode]:
        """UC-01: Load every node file; skip broken ones, report them and reserve their ids."""
        nodes: list[ExperimentNode] = []
        seen: set[str] = set()
        nodes_dir = self.project_dir / "nodes"
        files = sorted(nodes_dir.glob("*.md")) if nodes_dir.is_dir() else []
        for path in files:
            try:
                node = self._parse_file(path)
                if node.node_id != path.stem:
                    raise InvalidNodeFileError(
                        f"node_id {node.node_id} does not match file name {path.name}"
                    )
                if node.node_id in seen:
                    raise InvalidNodeFileError(f"duplicate node_id {node.node_id}")
            except InvalidNodeFileError as error:
                report.skipped_files.append((path.name, str(error)))
                if path.stem not in report.reserved_ids:
                    report.reserved_ids.append(path.stem)
                continue
            seen.add(node.node_id)
            report.loaded.append(node.node_id)
            nodes.append(node)
        return nodes

    # Part A
    def _parse_file(self, path: Path) -> ExperimentNode:
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            raise InvalidNodeFileError(f"cannot read file: {error}") from None
        lines = text.split("\n")
        if lines[0].rstrip() != "---":
            raise InvalidNodeFileError("missing frontmatter")
        end = next((i for i in range(1, len(lines)) if lines[i].rstrip() == "---"), None)
        if end is None:
            raise InvalidNodeFileError("frontmatter is not closed")
        try:
            data = yaml.safe_load("\n".join(lines[1:end]))
        except yaml.YAMLError:
            raise InvalidNodeFileError("bad YAML in frontmatter") from None
        notes = "\n".join(lines[end + 1:])
        if not isinstance(data, dict):
            raise InvalidNodeFileError("frontmatter is not a mapping")
        if "schema_version" not in data:
            raise InvalidNodeFileError("missing schema_version")
        version = data["schema_version"]
        if isinstance(version, bool) or version != SCHEMA_VERSION:
            raise InvalidNodeFileError(f"unsupported schema_version {version!r}")
        for key in _REQUIRED_KEYS:
            if key not in data:
                raise InvalidNodeFileError(f"missing {key}")

        node_id = data["node_id"]
        if not isinstance(node_id, str) or not _SAFE_ID.match(node_id):
            raise InvalidNodeFileError("invalid node_id")
        if not isinstance(data["title"], str):
            raise InvalidNodeFileError("title must be text")
        try:
            status = NodeStatus(data["status"])
        except ValueError:
            raise InvalidNodeFileError(f"unknown status {data['status']!r}") from None
        created_at = self._to_datetime(data["created_at"], "created_at")
        executed_at = None
        if data.get("executed_at") is not None:
            executed_at = self._to_datetime(data["executed_at"], "executed_at")
        parent_ids = data["parent_ids"]
        if not isinstance(parent_ids, list) or not all(isinstance(p, str) for p in parent_ids):
            raise InvalidNodeFileError("parent_ids must be a list of text")
        parameters = data["parameters"]
        if not isinstance(parameters, dict) or not all(isinstance(k, str) for k in parameters):
            raise InvalidNodeFileError("parameters must be a mapping with text keys")
        raw_results = data["results"]
        if not isinstance(raw_results, dict):
            raise InvalidNodeFileError("results must be a mapping")
        results: dict[str, float] = {}
        for key, value in raw_results.items():
            if (not isinstance(key, str) or isinstance(value, bool)
                    or not isinstance(value, (int, float)) or not math.isfinite(value)):
                raise InvalidNodeFileError("results must map names to numbers")
            results[key] = float(value)
        texts: dict[str, str] = {}
        for key in _OPTIONAL_TEXT_KEYS:
            value = data.get(key)
            if value is None:
                value = ""
            if not isinstance(value, str):
                raise InvalidNodeFileError(f"{key} must be text")
            texts[key] = value
        return ExperimentNode(
            node_id=node_id, title=data["title"], status=status, created_at=created_at,
            executed_at=executed_at, parent_ids=list(parent_ids), parameters=parameters,
            results=results, notes=notes, **texts,
        )

    @staticmethod
    def _to_datetime(value: Any, key: str) -> datetime:
        if isinstance(value, datetime):
            return value
        if isinstance(value, str):
            try:
                return datetime.fromisoformat(value)
            except ValueError:
                pass
        raise InvalidNodeFileError(f"{key} is not an ISO 8601 date")

    # Part A
    def _render_file(self, node: ExperimentNode) -> str:
        frontmatter = {
            "schema_version": SCHEMA_VERSION,
            "node_id": node.node_id,
            "title": node.title,
            "status": node.status.value,
            "created_at": node.created_at.isoformat(),
            "executed_at": node.executed_at.isoformat() if node.executed_at else None,
            "author": node.author,
            "code_file": node.code_file,
            "equation": node.equation,
            "expected_outcome": node.expected_outcome,
            "parent_ids": list(node.parent_ids),
            "parameters": node.parameters,
            "results": node.results,
        }
        yaml_text = yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True)
        return f"---\n{yaml_text}---\n{node.notes}"

    # Part A
    def _safe_write(self, path: Path, text: str) -> None:
        tmp = path.with_name(path.name + ".tmp")
        try:
            with open(tmp, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(text)
            os.replace(tmp, path)
        except BaseException:
            try:
                tmp.unlink()
            except OSError:
                pass
            raise
