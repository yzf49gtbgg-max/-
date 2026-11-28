from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
import uuid


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass(slots=True)
class Event:
    kind: str
    content: str
    source: str = "local"
    metadata: dict[str, Any] = field(default_factory=dict)
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: str = field(default_factory=utc_now)


@dataclass(slots=True)
class Goal:
    title: str
    rationale: str
    status: str = "proposed"
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: str = field(default_factory=utc_now)


@dataclass(slots=True)
class CycleReport:
    cycle_id: str
    events_processed: int
    notes_created: int
    goals_proposed: int
    summary: str
    created_at: str = field(default_factory=utc_now)
