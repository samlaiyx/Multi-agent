from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import json
from pathlib import Path
import uuid


@dataclass
class TaskSpec:
    title: str
    objective: str
    constraints: list[str] = field(default_factory=list)
    acceptance_criteria: list[str] = field(default_factory=list)


@dataclass
class ErrorInfo:
    error_type: str
    message: str
    attempt: int


@dataclass
class ReportArtifact:
    task_id: str
    created_at: str
    lifecycle: list[str]
    summary: str
    files: list[str]
    commands: list[str]
    review_outcome: str
    errors: list[ErrorInfo] = field(default_factory=list)


def utc_ts() -> str:
    return datetime.now(timezone.utc).isoformat()


def new_id(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:8]}"


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def to_dict(obj) -> dict:
    return asdict(obj)
