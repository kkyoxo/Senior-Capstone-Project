"""Small abstract interfaces (ports) used by the game layers.

Nothing in this module knows about tkinter or winsound.  The concrete
implementations live in ``policies.py``, ``storage.py`` and ``audio.py``.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Mapping, Sequence

Coord = tuple[int, int]
SoundWave = Sequence[tuple[int, int]]


class SpeedPolicy(ABC):
    """Strategy interface for converting a level into a tick delay."""

    @property
    @abstractmethod
    def key(self) -> str:
        """Stable identifier used in the score file."""

    @property
    @abstractmethod
    def label(self) -> str:
        """Text shown in the difficulty selector."""

    @abstractmethod
    def interval_ms(self, level: int) -> int:
        """Return the delay between two game ticks in milliseconds."""


class ScoreRepository(ABC):
    """Repository interface for loading and saving high scores."""

    @abstractmethod
    def load(self) -> dict[str, int]:
        """Return a score mapping; missing or invalid data becomes zero."""

    @abstractmethod
    def save(self, scores: Mapping[str, int]) -> None:
        """Persist the score mapping."""


class SoundPlayer(ABC):
    """Port for playing short sound-effect patterns."""

    @abstractmethod
    def play(self, pattern: SoundWave, *, enabled: bool = True) -> None:
        """Play a sequence of (frequency, duration_ms) pairs when enabled."""

