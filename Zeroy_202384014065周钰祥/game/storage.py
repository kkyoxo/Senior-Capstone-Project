"""JSON implementation of the score Repository."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Mapping

from .contracts import ScoreRepository


class JsonScoreRepository(ScoreRepository):
    """Store one non-negative integer per known difficulty in a JSON file."""

    def __init__(self, path: str | Path, known_keys: Iterable[str]) -> None:
        self.path = Path(path)
        self.known_keys = tuple(known_keys)

    def _zero_scores(self) -> dict[str, int]:
        return {key: 0 for key in self.known_keys}

    def load(self) -> dict[str, int]:
        scores = self._zero_scores()
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError, TypeError):
            return scores
        if not isinstance(raw, dict):
            return scores
        for key in scores:
            value = raw.get(key, 0)
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                scores[key] = max(0, int(value))
        return scores

    def save(self, scores: Mapping[str, int]) -> None:
        clean = self._zero_scores()
        for key in clean:
            value = scores.get(key, 0)
            if isinstance(value, (int, float)) and not isinstance(value, bool):
                clean[key] = max(0, int(value))
        try:
            self.path.write_text(
                json.dumps(clean, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError:
            # A read-only folder must not stop the game from running.
            pass

