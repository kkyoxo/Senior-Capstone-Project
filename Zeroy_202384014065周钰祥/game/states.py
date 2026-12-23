"""State-pattern objects for the screen flow.

Each state decides how keyboard and soft-key input should be handled.
States depend only on a small SessionContext protocol rather than the
concrete controller, which keeps the transitions easy to test.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import ClassVar, Protocol

from .contracts import Coord


class SessionContext(Protocol):
    """Operations that a flow state is allowed to call on its context."""

    def start_game(self) -> None: ...

    def show_menu(self) -> None: ...

    def start_playing_now(self) -> None: ...

    def pause(self) -> None: ...

    def resume(self) -> None: ...

    def queue_direction(self, direction: Coord) -> None: ...

    def cycle_difficulty(self, delta: int) -> None: ...


class FlowState(ABC):
    """Abstract base class for a screen state."""

    name: ClassVar[str] = ""

    @abstractmethod
    def handle_key(self, key: str, context: SessionContext) -> None:
        """Handle a lower-case tkinter key name."""

    def on_soft_ok(self, context: SessionContext) -> None:
        return None

    def on_pause_request(self, context: SessionContext) -> None:
        return None

    def on_back(self, context: SessionContext) -> None:
        context.show_menu()


DIRECTION_KEYS: dict[str, Coord] = {
    "up": (0, -1),
    "w": (0, -1),
    "down": (0, 1),
    "s": (0, 1),
    "left": (-1, 0),
    "a": (-1, 0),
    "right": (1, 0),
    "d": (1, 0),
}
ENTER_KEYS = ("return", "kp_enter")
PAUSE_KEYS = ("space", "p")


class MenuState(FlowState):
    name = "menu"

    def handle_key(self, key: str, context: SessionContext) -> None:
        if key in ENTER_KEYS:
            context.start_game()
        elif key in ("left", "a"):
            context.cycle_difficulty(-1)
        elif key in ("right", "d"):
            context.cycle_difficulty(1)

    def on_soft_ok(self, context: SessionContext) -> None:
        context.start_game()

    def on_back(self, context: SessionContext) -> None:
        return None


class CountdownState(FlowState):
    name = "countdown"

    def handle_key(self, key: str, context: SessionContext) -> None:
        if key in ENTER_KEYS or key == "space":
            context.start_playing_now()
        elif key == "escape":
            context.show_menu()

    def on_soft_ok(self, context: SessionContext) -> None:
        context.start_playing_now()


class PlayingState(FlowState):
    name = "playing"

    def handle_key(self, key: str, context: SessionContext) -> None:
        if key == "escape":
            context.show_menu()
        elif key == "r":
            context.start_game()
        elif key in PAUSE_KEYS:
            context.pause()
        elif key in DIRECTION_KEYS:
            context.queue_direction(DIRECTION_KEYS[key])

    def on_soft_ok(self, context: SessionContext) -> None:
        context.pause()

    def on_pause_request(self, context: SessionContext) -> None:
        context.pause()


class PausedState(FlowState):
    name = "paused"

    def handle_key(self, key: str, context: SessionContext) -> None:
        if key == "escape":
            context.show_menu()
        elif key == "r":
            context.start_game()
        elif key in PAUSE_KEYS:
            context.resume()

    def on_soft_ok(self, context: SessionContext) -> None:
        context.resume()

    def on_pause_request(self, context: SessionContext) -> None:
        context.resume()


class GameOverState(FlowState):
    name = "gameover"

    def handle_key(self, key: str, context: SessionContext) -> None:
        if key in ENTER_KEYS or key == "r":
            context.start_game()
        elif key == "escape":
            context.show_menu()

    def on_soft_ok(self, context: SessionContext) -> None:
        context.start_game()

