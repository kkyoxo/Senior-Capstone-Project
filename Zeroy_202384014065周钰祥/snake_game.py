#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nokia Snake - entry point.

The program is intentionally split into a small layered package:

    snake_game.py  -> composition root
    game/model.py  -> pure Snake rules
    game/states.py -> State-pattern screen flow
    game/policies.py -> Strategy/Factory for speed levels
    game/storage.py -> Repository for high scores
    game/audio.py -> Adapter around winsound
    game/view.py -> tkinter drawing
    game/session.py -> controller that connects the layers

Only the Python standard library is required. Double-click ``Play Snake.vbs``
to play (or run ``runtime\\python.exe -E -s -B snake_game.py``).
"""

from __future__ import annotations

import tkinter as tk

from game.session import NokiaSnakeApp


def main() -> None:
    root = tk.Tk()
    NokiaSnakeApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
