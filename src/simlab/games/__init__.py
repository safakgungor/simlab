"""Games (experiments). Each game module exposes build_jobs() and analyze()."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

from ..llm import ModelSpec


@dataclass
class Job:
    key: str  # unique and stable: used for resuming and for seeding
    model: ModelSpec
    participant_id: str
    task: str
    system: str | None
    user: str
    schema: dict
    validate: Callable[[dict], Any]  # returns the cleaned value or raises ValueError
    meta: dict[str, Any] = field(default_factory=dict)


def get_game(name: str):
    if name == "ultimatum":
        from . import ultimatum

        return ultimatum
    raise ValueError(f"Unknown game: {name!r}. Available: ultimatum")
