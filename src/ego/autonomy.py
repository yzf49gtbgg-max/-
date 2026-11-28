from __future__ import annotations

from dataclasses import dataclass

from .core import CognitiveCore
from .models import CycleReport, Event


@dataclass(slots=True)
class AutonomyLimits:
    max_events_per_cycle: int = 20
    max_cycles_per_session: int = 5


class HybridAutonomy:
    """Event + scheduled/manual cycles + self-proposed goals, with hard limits.

    This foundation deliberately does not run an infinite background loop.
    A host scheduler may call run_cycle() under an explicit resource budget.
    """

    def __init__(self, core: CognitiveCore, limits: AutonomyLimits | None = None):
        self.core = core
        self.limits = limits or AutonomyLimits()
        self._cycles_this_session = 0

    def on_event(self, event: Event) -> None:
        self.core.perceive(event)

    def run_cycle(self) -> CycleReport:
        if self._cycles_this_session >= self.limits.max_cycles_per_session:
            raise RuntimeError("Session cycle limit reached.")
        self._cycles_this_session += 1
        return self.core.process_cycle(self.limits.max_events_per_cycle)

    def reset_session_budget(self) -> None:
        self._cycles_this_session = 0
