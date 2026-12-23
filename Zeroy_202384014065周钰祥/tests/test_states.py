from __future__ import annotations

import unittest

from game.states import (
    CountdownState,
    GameOverState,
    MenuState,
    PausedState,
    PlayingState,
)


class FakeContext:
    def __init__(self) -> None:
        self.calls: list[tuple] = []

    def start_game(self) -> None:
        self.calls.append(("start_game",))

    def show_menu(self) -> None:
        self.calls.append(("show_menu",))

    def start_playing_now(self) -> None:
        self.calls.append(("start_playing_now",))

    def pause(self) -> None:
        self.calls.append(("pause",))

    def resume(self) -> None:
        self.calls.append(("resume",))

    def queue_direction(self, direction) -> None:
        self.calls.append(("queue_direction", direction))

    def cycle_difficulty(self, delta: int) -> None:
        self.calls.append(("cycle_difficulty", delta))


class StatePatternTests(unittest.TestCase):
    def setUp(self) -> None:
        self.context = FakeContext()

    def test_menu_enter_starts_game(self) -> None:
        MenuState().handle_key("return", self.context)
        self.assertEqual(self.context.calls, [("start_game",)])

    def test_menu_arrows_change_difficulty(self) -> None:
        MenuState().handle_key("left", self.context)
        MenuState().handle_key("d", self.context)
        self.assertEqual(
            self.context.calls,
            [("cycle_difficulty", -1), ("cycle_difficulty", 1)],
        )

    def test_countdown_can_be_skipped_or_cancelled(self) -> None:
        CountdownState().handle_key("space", self.context)
        CountdownState().handle_key("escape", self.context)
        self.assertEqual(
            self.context.calls,
            [("start_playing_now",), ("show_menu",)],
        )

    def test_playing_handles_direction_pause_restart_and_menu(self) -> None:
        state = PlayingState()
        state.handle_key("up", self.context)
        state.handle_key("space", self.context)
        state.handle_key("r", self.context)
        state.handle_key("escape", self.context)
        self.assertEqual(
            self.context.calls,
            [
                ("queue_direction", (0, -1)),
                ("pause",),
                ("start_game",),
                ("show_menu",),
            ],
        )

    def test_playing_ignores_reverse_input(self) -> None:
        # Reversal is rejected by the model, not by the state.
        # The state should still forward the requested direction.
        PlayingState().handle_key("left", self.context)
        self.assertEqual(
            self.context.calls,
            [("queue_direction", (-1, 0))],
        )

    def test_paused_resumes_but_ignores_directions(self) -> None:
        state = PausedState()
        state.handle_key("up", self.context)
        state.handle_key("space", self.context)
        self.assertEqual(self.context.calls, [("resume",)])

    def test_game_over_restarts_or_returns_to_menu(self) -> None:
        state = GameOverState()
        state.handle_key("return", self.context)
        state.handle_key("escape", self.context)
        self.assertEqual(
            self.context.calls,
            [("start_game",), ("show_menu",)],
        )

    def test_soft_keys_follow_current_state(self) -> None:
        MenuState().on_soft_ok(self.context)
        PlayingState().on_soft_ok(self.context)
        PausedState().on_soft_ok(self.context)
        GameOverState().on_soft_ok(self.context)
        self.assertEqual(
            self.context.calls,
            [("start_game",), ("pause",), ("resume",), ("start_game",)],
        )

    def test_back_goes_to_menu_except_in_menu(self) -> None:
        MenuState().on_back(self.context)
        PlayingState().on_back(self.context)
        self.assertEqual(self.context.calls, [("show_menu",)])


if __name__ == "__main__":
    unittest.main()

