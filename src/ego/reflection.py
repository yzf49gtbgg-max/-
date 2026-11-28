from __future__ import annotations
from dataclasses import dataclass
from .memory import MemoryStore

@dataclass(frozen=True, slots=True)
class Reflection:
    summary: str
    observations_reviewed: int
    open_goals: int

class ReflectionEngine:
    """Produces transparent summaries from stored records."""
    def __init__(self, memory: MemoryStore):
        self.memory = memory

    def reflect(self) -> Reflection:
        events = self.memory.recent_events(25)
        goals = self.memory.list_goals("proposed")
        summary = (f"Reviewed {len(events)} recent event(s). "
                   f"There are {len(goals)} proposed goal(s) awaiting approval.")
        return Reflection(summary, len(events), len(goals))
