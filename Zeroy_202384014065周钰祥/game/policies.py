"""Difficulty/speed strategies.

``LinearSpeedPolicy`` is the interchangeable Strategy; the small factory
below creates the three named configurations used by the UI.
"""

from __future__ import annotations

from .contracts import SpeedPolicy


class LinearSpeedPolicy(SpeedPolicy):
    """A strategy whose tick delay decreases by a fixed amount per level."""

    def __init__(
        self,
        key: str,
        label: str,
        base_ms: int,
        *,
        minimum_ms: int = 58,
        decrease_per_level: int = 8,
    ) -> None:
        self._key = key
        self._label = label
        self.base_ms = base_ms
        self.minimum_ms = minimum_ms
        self.decrease_per_level = decrease_per_level

    @property
    def key(self) -> str:
        return self._key

    @property
    def label(self) -> str:
        return self._label

    def interval_ms(self, level: int) -> int:
        safe_level = max(1, int(level))
        return max(
            self.minimum_ms,
            self.base_ms - (safe_level - 1) * self.decrease_per_level,
        )

    def __repr__(self) -> str:
        return f"LinearSpeedPolicy({self._key!r}, base_ms={self.base_ms})"


class SpeedPolicyFactory:
    """Create one of the supported speed strategies by its stable key."""

    _registry: dict[str, SpeedPolicy] = {
        "classic": LinearSpeedPolicy("classic", "经典", 152),
        "fast": LinearSpeedPolicy("fast", "快速", 118),
        "master": LinearSpeedPolicy("master", "极限", 92),
    }

    @classmethod
    def keys(cls) -> tuple[str, ...]:
        return tuple(cls._registry)

    @classmethod
    def create(cls, key: str) -> SpeedPolicy:
        try:
            return cls._registry[key]
        except KeyError as exc:
            raise ValueError(f"unknown difficulty: {key!r}") from exc


DIFFICULTY_ORDER = SpeedPolicyFactory.keys()
DIFFICULTIES: dict[str, SpeedPolicy] = {
    key: SpeedPolicyFactory.create(key) for key in DIFFICULTY_ORDER
}

