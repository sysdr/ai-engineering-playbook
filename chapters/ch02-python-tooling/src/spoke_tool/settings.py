"""Settings come from the environment, are checked once at startup, and are typed afterward."""

from __future__ import annotations

import os
import pathlib
from dataclasses import dataclass

from playbook.data import spoke_data


class SettingsError(ValueError):
    pass


# --8<-- [start:settings]
@dataclass(frozen=True)
class Settings:
    db: pathlib.Path
    currency: str = "USD"
    max_results: int = 5
    log_level: str = "WARNING"

    @classmethod
    def from_env(cls, env: dict[str, str] | None = None) -> Settings:
        env = dict(os.environ if env is None else env)
        db = pathlib.Path(env.get("SPOKE_DB", spoke_data() / "spoke.db"))
        if not db.exists():
            raise SettingsError(f"SPOKE_DB points at {db}, which does not exist")  # (1)
        try:
            max_results = int(env.get("SPOKE_MAX_RESULTS", "5"))
        except ValueError:
            raise SettingsError("SPOKE_MAX_RESULTS must be a whole number") from None
        if not 1 <= max_results <= 50:
            raise SettingsError("SPOKE_MAX_RESULTS must be between 1 and 50")
        return cls(
            db,
            env.get("SPOKE_CURRENCY", "USD"),
            max_results,
            env.get("SPOKE_LOG_LEVEL", "WARNING").upper(),
        )


# --8<-- [end:settings]
