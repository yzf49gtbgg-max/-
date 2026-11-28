import os
from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class Settings:
    deployment: str = "private"
    max_events_per_cycle: int = 20
    max_cycles_per_session: int = 5

    @classmethod
    def from_env(cls) -> "Settings":
        deployment = os.getenv("EGO_DEPLOYMENT", "private").lower()
        if deployment not in {"private", "public"}:
            raise ValueError("EGO_DEPLOYMENT must be private or public")
        return cls(deployment=deployment)
