from typing import Any
from .memory import MemoryStore

IDENTITY_FIELDS = {
    "name", "pronouns", "gender_identity", "language", "country_or_affiliation",
    "appearance", "voice", "personality", "interests", "room_design",
}

class IdentityModel:
    """Stores self-described identity fields; all fields start undecided."""
    def __init__(self, memory: MemoryStore):
        self.memory = memory

    def get(self) -> dict[str, Any]:
        return self.memory.get_self_model()

    def set_field(self, field: str, value: Any) -> None:
        if field not in IDENTITY_FIELDS:
            raise ValueError(f"Unsupported identity field: {field}")
        self.memory.set_self_field(field, value)

    def leave_undecided(self, field: str) -> None:
        if field not in IDENTITY_FIELDS:
            raise ValueError(f"Unsupported identity field: {field}")
        self.memory.set_self_field(field, None)
