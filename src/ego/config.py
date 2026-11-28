from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class Settings:
    deployment: str = "private"
    max_events_per_cycle: int = 20
    max_cycles_per_session: int = 5
    data_root: Path = Path(".ego")

    @property
    def data_dir(self) -> Path:
        # PRIVATE and PUBLIC always get separate namespaces under the same root.
        return self.data_root / self.deployment

    @property
    def database_path(self) -> Path:
        return self.data_dir / "ego.sqlite3"

    @classmethod
    def from_env(cls) -> "Settings":
        deployment = os.getenv("EGO_DEPLOYMENT", "private").strip().lower()
        if deployment not in {"private", "public"}:
            raise ValueError("EGO_DEPLOYMENT must be private or public")
        root = Path(os.getenv("EGO_DATA_ROOT", ".ego")).expanduser()
        return cls(deployment=deployment, data_root=root)
