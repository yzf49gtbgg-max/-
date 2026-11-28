from __future__ import annotations

import uuid

from .memory import MemoryStore
from .models import CycleReport, Event, Goal


class CognitiveCore:
    """Coordinates perception, memory, reflection, and bounded goal proposals."""

    def __init__(self, memory: MemoryStore | None = None) -> None:
        self.memory = memory or MemoryStore()

    def perceive(self, event: Event) -> None:
        if not event.content.strip():
            raise ValueError("Event content cannot be empty.")
        self.memory.add_event(event)

    def process_cycle(self, event_limit: int = 20) -> CycleReport:
        if not 1 <= event_limit <= 100:
            raise ValueError("event_limit must be between 1 and 100.")
        events = self.memory.recent_events(event_limit)
        notes_created = 0

        for event in events:
            if event["kind"] in {"observation", "reflection", "user_message"}:
                note = f"[{event['kind']}] {event['content']}"
                self.memory.add_note(note, event["id"])
                notes_created += 1

        summary = (
            f"Reviewed {len(events)} recent event(s); "
            f"created {notes_created} memory note(s)."
        )
        return CycleReport(
            cycle_id=str(uuid.uuid4()),
            events_processed=len(events),
            notes_created=notes_created,
            goals_proposed=0,
            summary=summary,
        )

    def propose_goal(self, title: str, rationale: str) -> Goal:
        if not title.strip() or not rationale.strip():
            raise ValueError("A goal needs both a title and a rationale.")
        goal = Goal(title=title.strip(), rationale=rationale.strip())
        self.memory.add_goal(goal)
        return goal

    def self_model(self) -> dict:
        return self.memory.get_self_model()
