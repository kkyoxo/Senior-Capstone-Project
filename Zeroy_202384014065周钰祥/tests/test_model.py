from __future__ import annotations

import random
import unittest
from collections import deque

from game.model import GameModel, Outcome


class GameModelTests(unittest.TestCase):
    def setUp(self) -> None:
        self.game = GameModel(rng=random.Random(1))
        self.game.snake = deque([(7, 7), (6, 7), (5, 7), (4, 7)])
        self.game.direction = (1, 0)
        self.game.pending_dirs.clear()
        self.game.food = (15, 10)
        self.game.bonus = None
        self.game.bonus_ttl = 0
        self.game.over = False
        self.game.death_cause = None
        self.game.score = 0
        self.game.fruits_eaten = 0
        self.game.level = 1

    def test_rejects_reverse_and_duplicate_directions(self) -> None:
        self.game.queue_direction((1, 0))
        self.game.queue_direction((-1, 0))
        self.game.queue_direction((0, -1))
        self.game.queue_direction((0, -1))
        self.assertEqual(list(self.game.pending_dirs), [(0, -1)])

    def test_can_queue_two_valid_turns(self) -> None:
        self.game.queue_direction((0, -1))
        self.game.queue_direction((-1, 0))
        self.assertEqual(list(self.game.pending_dirs), [(0, -1), (-1, 0)])

    def test_wall_collision_ends_round(self) -> None:
        self.game.snake = deque([(0, 5), (1, 5), (2, 5), (3, 5)])
        self.game.direction = (-1, 0)
        result = self.game.step()
        self.assertEqual(result.outcome, Outcome.HIT_WALL)
        self.assertTrue(result.is_game_over)
        self.assertTrue(self.game.over)

    def test_self_collision_ends_round(self) -> None:
        self.game.snake = deque([(5, 5), (4, 5), (4, 6), (5, 6), (6, 6)])
        self.game.direction = (0, 1)
        result = self.game.step()
        self.assertEqual(result.outcome, Outcome.HIT_SELF)
        self.assertTrue(result.is_game_over)

    def test_tail_cell_is_safe_when_tail_moves_away(self) -> None:
        self.game.snake = deque([(5, 5), (5, 6), (6, 6), (6, 5)])
        self.game.direction = (1, 0)
        result = self.game.step()
        self.assertEqual(result.outcome, Outcome.MOVED)
        self.assertEqual(self.game.snake[0], (6, 5))
        self.assertFalse(self.game.over)

    def test_eating_food_grows_snake_and_raises_level_every_four_foods(self) -> None:
        self.game.food = (8, 7)
        self.game.fruits_eaten = 3
        self.game.level = 1
        result = self.game.step()
        self.assertEqual(result.outcome, Outcome.ATE_FOOD)
        self.assertTrue(result.ate_food)
        self.assertTrue(result.level_up)
        self.assertEqual(self.game.score, 10)
        self.assertEqual(self.game.fruits_eaten, 4)
        self.assertEqual(self.game.level, 2)
        self.assertEqual(len(self.game.snake), 5)
        self.assertNotIn(self.game.food, set(self.game.snake))

    def test_bonus_gives_fifty_points_and_is_consumed(self) -> None:
        self.game.bonus = (8, 7)
        self.game.bonus_ttl = 10
        result = self.game.step()
        self.assertEqual(result.outcome, Outcome.ATE_BONUS)
        self.assertTrue(result.ate_bonus)
        self.assertEqual(self.game.score, 50)
        self.assertIsNone(self.game.bonus)
        self.assertEqual(len(self.game.snake), 5)

    def test_bonus_expires_after_its_countdown(self) -> None:
        self.game.bonus = (0, 0)
        self.game.bonus_ttl = 1
        result = self.game.step()
        self.assertTrue(result.bonus_expired)
        self.assertIsNone(self.game.bonus)
        self.assertEqual(self.game.bonus_ttl, 0)

    def test_bonus_spawns_after_every_fifth_food(self) -> None:
        self.game.food = (8, 7)
        self.game.fruits_eaten = 4
        result = self.game.step()
        self.assertTrue(result.ate_food)
        self.assertIsNotNone(self.game.bonus)
        self.assertEqual(self.game.bonus_ttl, 45)

    def test_spawned_food_is_never_on_the_snake(self) -> None:
        for seed in range(30):
            game = GameModel(rng=random.Random(seed))
            self.assertNotIn(game.food, set(game.snake))


if __name__ == "__main__":
    unittest.main()

