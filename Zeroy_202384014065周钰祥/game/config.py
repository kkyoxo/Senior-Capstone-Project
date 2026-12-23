"""Board geometry shared by the domain model."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BoardSpec:
    """Immutable description of the playing board."""

    columns: int = 20
    rows: int = 14

    def contains(self, cell: tuple[int, int]) -> bool:
        x, y = cell
        return 0 <= x < self.columns and 0 <= y < self.rows

    def start_snake(self) -> tuple[tuple[int, int], ...]:
        """Return a four-cell horizontal snake near the centre of the board."""
        y = self.rows // 2
        head_x = min(self.columns - 2, max(4, self.columns // 3 + 1))
        return tuple((head_x - offset, y) for offset in range(4))

    @property
    def cell_count(self) -> int:
        return self.columns * self.rows


DEFAULT_BOARD = BoardSpec()

