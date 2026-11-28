from __future__ import annotations
from dataclasses import dataclass
from .models import Event

@dataclass(frozen=True, slots=True)
class AttentionScore:
    event_id: str
    score: float
    reason: str

class Attention:
    """Transparent baseline prioritizer; replaceable by a learned scorer."""
    PRIORITY = {"user_message": 1.0, "system_alert": 1.0, "observation": 0.6,
                "reflection": 0.5, "background": 0.2}

    def score(self, event: Event) -> AttentionScore:
        base = self.PRIORITY.get(event.kind, 0.3)
        urgent = bool(event.metadata.get("urgent", False))
        return AttentionScore(event.id, min(1.0, base + (0.4 if urgent else 0.0)),
                              "urgent metadata" if urgent else f"event kind: {event.kind}")

    def rank(self, events: list[Event]) -> list[AttentionScore]:
        return sorted((self.score(e) for e in events), key=lambda x: x.score, reverse=True)
