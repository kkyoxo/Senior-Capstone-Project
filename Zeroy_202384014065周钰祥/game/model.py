"""Pure Snake rules, independent of tkinter.

The model owns the snake, food, score and level.  It does not draw anything
and does not know which screen is visible; the controller interprets the
small ``StepResult`` returned by ``step()``.
"""

from __future__ import annotations

import random
from collections import deque
from dataclasses import dataclass
from enum import Enum, auto

from .config import DEFAULT_BOARD, BoardSpec
from .contracts import Coord


class Outcome(Enum):
    MOVED = auto()
    ATE_FOOD = auto()
    ATE_BONUS = auto()
    HIT_WALL = auto()
    HIT_SELF = auto()
    BOARD_FULL = auto()


@dataclass(frozen=True)
class StepResult:
    """Value object describing everything the controller needs after a tick."""

    outcome: Outcome
    ate_food: bool = False
    ate_bonus: bool = False
    level_up: bool = False
    bonus_expired: bool = False

    @property
    def is_game_over(self) -> bool:
        return self.outcome in (
            Outcome.HIT_WALL,
            Outcome.HIT_SELF,
            Outcome.BOARD_FULL,
        )


class GameModel:
    """Rules-only implementation of Snake."""

    MAX_LEVEL = 9
    BONUS_TTL_TICKS = 46
    BONUS_SPAWN_EVERY = 5
    LEVEL_UP_EVERY = 4
    FOOD_POINTS = 10
    BONUS_POINTS = 50

    def __init__(
        self,
        board: BoardSpec = DEFAULT_BOARD,
        rng: random.Random | None = None,
    ) -> None:
        self.board = board
        self.rng = rng if rng is not None else random.Random()
        self.snake: deque[Coord] = deque()
        self.direction: Coord = (1, 0)
        self.pending_dirs: deque[Coord] = deque()
        self.food: Coord | None = None
        self.bonus: Coord | None = None
        self.bonus_ttl = 0
        self.score = 0
        self.fruits_eaten = 0
        self.level = 1
        self.over = False
        self.death_cause: Outcome | None = None
        self.reset()

    def reset(self) -> None:
        self.snake = deque(self.board.start_snake())
        self.direction = (1, 0)
        self.pending_dirs.clear()
        self.food = None
        self.bonus = None
        self.bonus_ttl = 0
        self.score = 0
        self.fruits_eaten = 0
        self.level = 1
        self.over = False
        self.death_cause = None
        self.food = self._spawn_food()

    def clear_pending_directions(self) -> None:
        self.pending_dirs.clear()

    def queue_direction(self, new_direction: Coord) -> None:
        """Queue a turn unless it is the same or an immediate reversal."""
        base = self.pending_dirs[-1] if self.pending_dirs else self.direction
        if new_direction == base or new_direction == (-base[0], -base[1]):
            return
        if len(self.pending_dirs) < 2:
            self.pending_dirs.append(new_direction)

    def _empty_cells(self) -> list[Coord]:
        occupied = set(self.snake)
        if self.food is not None:
            occupied.add(self.food)
        if self.bonus is not None:
            occupied.add(self.bonus)
        return [
            (x, y)
            for y in range(self.board.rows)
            for x in range(self.board.columns)
            if (x, y) not in occupied
        ]

    def _spawn_food(self) -> Coord | None:
        empty = self._empty_cells()
        return self.rng.choice(empty) if empty else None

    def _spawn_bonus(self) -> None:
        empty = self._empty_cells()
        if empty:
            self.bonus = self.rng.choice(empty)
            self.bonus_ttl = self.BONUS_TTL_TICKS

    def step(self) -> StepResult:
        """Advance the game by one tick and return a small result object."""
        if self.over:
            return StepResult(Outcome.MOVED)

        if self.pending_dirs:
            self.direction = self.pending_dirs.popleft()

        hx, hy = self.snake[0]
        dx, dy = self.direction
        new_head = (hx + dx, hy + dy)

        if not self.board.contains(new_head):
            self.over = True
            self.death_cause = Outcome.HIT_WALL
            return StepResult(Outcome.HIT_WALL)

        eat_food = new_head == self.food
        eat_bonus = self.bonus is not None and new_head == self.bonus
        grows = eat_food or eat_bonus

        occupied = set(self.snake)
        if not grows:
            occupied.discard(self.snake[-1])
        if new_head in occupied:
            self.over = True
            self.death_cause = Outcome.HIT_SELF
            return StepResult(Outcome.HIT_SELF)

        self.snake.appendleft(new_head)
        if not grows:
            self.snake.pop()

        level_up = False
        if eat_food:
            self.score += self.FOOD_POINTS
            self.fruits_eaten += 1
            new_level = min(
                self.MAX_LEVEL,
                1 + self.fruits_eaten // self.LEVEL_UP_EVERY,
            )
            if new_level > self.level:
                self.level = new_level
                level_up = True
            self.food = self._spawn_food()
            if self.food is None:
                self.over = True
                self.death_cause = Outcome.BOARD_FULL
                return StepResult(
                    Outcome.BOARD_FULL,
                    ate_food=True,
                    level_up=level_up,
                )
            if (
                self.fruits_eaten % self.BONUS_SPAWN_EVERY == 0
                and self.bonus is None
            ):
                self._spawn_bonus()

        if eat_bonus:
            self.score += self.BONUS_POINTS
            self.bonus = None
            self.bonus_ttl = 0

        bonus_expired = False
        if self.bonus is not None:
            self.bonus_ttl -= 1
            if self.bonus_ttl <= 0:
                self.bonus = None
                self.bonus_ttl = 0
                bonus_expired = True

        if eat_food:
            outcome = Outcome.ATE_FOOD
        elif eat_bonus:
            outcome = Outcome.ATE_BONUS
        else:
            outcome = Outcome.MOVED
        return StepResult(
            outcome,
            ate_food=eat_food,
            ate_bonus=eat_bonus,
            level_up=level_up,
            bonus_expired=bonus_expired,
        )

