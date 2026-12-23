from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from game.policies import SpeedPolicyFactory
from game.storage import JsonScoreRepository


class StrategyAndRepositoryTests(unittest.TestCase):
    def test_factory_returns_distinct_speed_strategies(self) -> None:
        classic = SpeedPolicyFactory.create("classic")
        fast = SpeedPolicyFactory.create("fast")
        master = SpeedPolicyFactory.create("master")
        self.assertEqual(classic.interval_ms(1), 152)
        self.assertEqual(fast.interval_ms(1), 118)
        self.assertEqual(master.interval_ms(1), 92)
        self.assertLess(fast.interval_ms(1), classic.interval_ms(1))
        self.assertGreaterEqual(fast.interval_ms(99), 58)

    def test_unknown_difficulty_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            SpeedPolicyFactory.create("does-not-exist")

    def test_json_repository_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "scores.json"
            repo = JsonScoreRepository(path, ["classic", "fast", "master"])
            self.assertEqual(
                repo.load(),
                {"classic": 0, "fast": 0, "master": 0},
            )
            repo.save({"classic": 120, "fast": -4, "master": "bad"})
            self.assertEqual(
                repo.load(),
                {"classic": 120, "fast": 0, "master": 0},
            )

    def test_repository_recovers_from_corrupt_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "scores.json"
            path.write_text("not json", encoding="utf-8")
            repo = JsonScoreRepository(path, ["classic", "fast", "master"])
            self.assertEqual(
                repo.load(),
                {"classic": 0, "fast": 0, "master": 0},
            )


if __name__ == "__main__":
    unittest.main()

