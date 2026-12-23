"""Application controller for Nokia Snake.

The controller is deliberately thin: it owns timers and coordinates the
model, the current flow state, the score repository, the sound port and the
view.  It does not draw pixels or implement Snake rules itself.
"""

from __future__ import annotations

import random
import time
import tkinter as tk
from pathlib import Path
from typing import Mapping

from .audio import WinsoundSoundPlayer
from .contracts import (
    Coord,
    ScoreRepository,
    SoundPlayer,
    SoundWave,
    SpeedPolicy,
)
from .model import GameModel, Outcome, StepResult
from .policies import SpeedPolicyFactory
from .states import (
    CountdownState,
    FlowState,
    GameOverState,
    MenuState,
    PausedState,
    PlayingState,
)
from .storage import JsonScoreRepository
from .view import SnakeView, ViewState

APP_DIR = Path(__file__).resolve().parent.parent
SCORE_FILE = APP_DIR / "snake_scores.json"

SOUNDS: dict[str, SoundWave] = {
    "start": ((660, 35), (880, 45)),
    "countdown": ((760, 30),),
    "go": ((1046, 45),),
    "pause": ((587, 35),),
    "resume": ((784, 35),),
    "eat": ((988, 26), (1318, 35)),
    "level": ((660, 26), (880, 26), (1100, 50)),
    "bonus": ((880, 28), (1175, 28), (1568, 55)),
    "death": ((392, 90), (330, 110), (262, 130), (196, 170)),
    "ui": ((740, 25),),
    "sound_on": ((880, 35), (1100, 35)),
}

DEATH_MESSAGES: dict[Outcome, str] = {
    Outcome.HIT_WALL: "撞到边框了",
    Outcome.HIT_SELF: "咬到自己了",
    Outcome.BOARD_FULL: "整块屏幕都被你填满了！",
}


class NokiaSnakeApp:
    """Composition root and controller for one game window."""

    def __init__(
        self,
        root: tk.Tk,
        *,
        repository: ScoreRepository | None = None,
        sound: SoundPlayer | None = None,
        rng: random.Random | None = None,
    ) -> None:
        self.root = root
        self.repository: ScoreRepository = (
            repository
            if repository is not None
            else JsonScoreRepository(
                SCORE_FILE,
                SpeedPolicyFactory.keys(),
            )
        )
        self.sound: SoundPlayer = (
            sound if sound is not None else WinsoundSoundPlayer()
        )
        self.model = GameModel(rng=rng)
        self.scores: dict[str, int] = self.repository.load()

        self.difficulty = SpeedPolicyFactory.keys()[0]
        self.policy: SpeedPolicy = SpeedPolicyFactory.create(self.difficulty)
        self.sound_on = True
        self.state: FlowState = MenuState()
        self.countdown = 3
        self.death_reason = ""
        self.new_best = False
        self.last_score = 0
        self.toast = ""
        self.toast_until = 0.0
        self._timer: str | None = None

        self.view = SnakeView(root, self._actions())
        self.root.bind("<KeyPress>", self._on_key)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.bind("<Destroy>", self._on_destroy, add="+")
        self._render()
        self.root.after(220, self.view.focus_game)

    # ------------------------------------------------------------------ setup

    def _actions(self) -> Mapping[str, object]:
        """Actions passed to the view as callbacks (inversion of control)."""
        return {
            "start_game": self.start_game,
            "toggle_sound": self.toggle_sound,
            "set_difficulty": self.set_difficulty,
            "toggle_pause": self.on_pause_request,
            "soft_ok": self.on_soft_ok,
            "soft_back": self.on_back,
        }

    def _snapshot(self) -> ViewState:
        now = time.monotonic()
        visible_toast = self.toast if self.toast and now < self.toast_until else ""
        return ViewState(
            state=self.state.name,
            difficulty=self.difficulty,
            sound_on=self.sound_on,
            scores=dict(self.scores),
            snake=tuple(self.model.snake),
            direction=self.model.direction,
            food=self.model.food,
            bonus=self.model.bonus,
            bonus_ttl=self.model.bonus_ttl,
            score=self.model.score,
            level=self.model.level,
            countdown=self.countdown,
            death_reason=self.death_reason,
            last_score=self.last_score,
            new_best=self.new_best,
            toast=visible_toast,
        )

    def _render(self) -> None:
        self.view.render(self._snapshot())

    # ------------------------------------------------------------------ flow

    def show_menu(self) -> None:
        self._cancel_timer()
        self.state = MenuState()
        self.model.clear_pending_directions()
        self._render()
        self.view.canvas.focus_set()

    def start_game(self) -> None:
        self._cancel_timer()
        self.model.reset()
        self.state = CountdownState()
        self.countdown = 3
        self.new_best = False
        self.last_score = 0
        self.death_reason = ""
        self.toast = ""
        self.toast_until = 0.0
        self._play("start")
        self._render()
        self._timer = self.root.after(620, self._countdown_step)

    def _countdown_step(self) -> None:
        self._timer = None
        if not isinstance(self.state, CountdownState):
            return
        self.countdown -= 1
        if self.countdown <= 0:
            self._begin_playing(play_sound=True)
            return
        self._play("countdown")
        self._render()
        self._timer = self.root.after(620, self._countdown_step)

    def start_playing_now(self) -> None:
        if not isinstance(self.state, CountdownState):
            return
        self._begin_playing(play_sound=False)

    def _begin_playing(self, *, play_sound: bool) -> None:
        self._cancel_timer()
        self.state = PlayingState()
        if play_sound:
            self._play("go")
        self._render()
        self._schedule_tick()

    def pause(self) -> None:
        if not isinstance(self.state, PlayingState):
            return
        self._cancel_timer()
        self.state = PausedState()
        self._play("pause")
        self._render()

    def resume(self) -> None:
        if not isinstance(self.state, PausedState):
            return
        self.state = PlayingState()
        self._play("resume")
        self._render()
        self._schedule_tick()

    # ------------------------------------------------------------------ input

    def _on_key(self, event: tk.Event) -> None:
        key = (event.keysym or "").lower()
        if key == "m":
            self.toggle_sound()
            return
        self.state.handle_key(key, self)

    def queue_direction(self, direction: Coord) -> None:
        self.model.queue_direction(direction)

    def cycle_difficulty(self, delta: int) -> None:
        keys = SpeedPolicyFactory.keys()
        index = keys.index(self.difficulty)
        self.set_difficulty(keys[(index + delta) % len(keys)])

    def set_difficulty(self, key: str) -> None:
        self.policy = SpeedPolicyFactory.create(key)
        self.difficulty = key
        self._play("ui")
        self._render()

    def toggle_sound(self) -> None:
        self.sound_on = not self.sound_on
        if self.sound_on:
            self._play("sound_on")
        self._render()

    def on_soft_ok(self) -> None:
        self.state.on_soft_ok(self)

    def on_pause_request(self) -> None:
        self.state.on_pause_request(self)

    def on_back(self) -> None:
        self.state.on_back(self)

    # ------------------------------------------------------------------ loop

    def _tick_interval(self) -> int:
        return self.policy.interval_ms(self.model.level)

    def _schedule_tick(self) -> None:
        self._cancel_timer()
        self._timer = self.root.after(self._tick_interval(), self._tick)

    def _tick(self) -> None:
        self._timer = None
        if not isinstance(self.state, PlayingState):
            return
        result = self.model.step()
        self._handle_step_result(result)
        if result.is_game_over:
            self._finish_game(result.outcome)
            return
        self._render()
        self._schedule_tick()

    def _handle_step_result(self, result: StepResult) -> None:
        now = time.monotonic()
        if result.ate_food:
            self.toast = "+10"
            self.toast_until = now + 0.8
            self._play("eat")
            if result.level_up:
                self.toast = "LEVEL UP"
                self._play("level")
        elif result.ate_bonus:
            self.toast = "BONUS +50"
            self.toast_until = now + 1.0
            self._play("bonus")

    def _finish_game(self, cause: Outcome) -> None:
        self._cancel_timer()
        self.state = GameOverState()
        self.death_reason = DEATH_MESSAGES.get(cause, "游戏结束")
        self.last_score = self.model.score
        old_best = self.scores.get(self.difficulty, 0)
        self.new_best = self.model.score > old_best
        if self.new_best:
            self.scores[self.difficulty] = self.model.score
            self._save_scores()
        self._play("death")
        self._render()

    def _play(self, name: str) -> None:
        self.sound.play(SOUNDS[name], enabled=self.sound_on)

    # ------------------------------------------------------------------ lifecycle

    def _cancel_timer(self) -> None:
        if self._timer is not None:
            try:
                self.root.after_cancel(self._timer)
            except tk.TclError:
                pass
            self._timer = None

    def _save_scores(self) -> None:
        self.repository.save(self.scores)

    def _on_close(self) -> None:
        self._cancel_timer()
        self._save_scores()
        try:
            self.root.destroy()
        except tk.TclError:
            pass

    def _on_destroy(self, event: tk.Event) -> None:
        if event.widget is self.root:
            self._save_scores()
