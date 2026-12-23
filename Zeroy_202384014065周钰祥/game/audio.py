"""Sound-player implementations (an Adapter around winsound)."""

from __future__ import annotations

import threading

from .contracts import SoundPlayer, SoundWave


class SilentSoundPlayer(SoundPlayer):
    """No-op implementation used on non-Windows systems and in tests."""

    def play(self, pattern: SoundWave, *, enabled: bool = True) -> None:
        return None


class WinsoundSoundPlayer(SoundPlayer):
    """Adapt the Windows ``winsound.Beep`` API to the SoundPlayer port."""

    def play(self, pattern: SoundWave, *, enabled: bool = True) -> None:
        if not enabled:
            return
        try:
            import winsound
        except Exception:
            return

        def worker() -> None:
            try:
                for frequency, duration in pattern:
                    winsound.Beep(int(frequency), int(duration))
            except Exception:
                # Sound is a nice-to-have; never crash the game for it.
                return

        threading.Thread(target=worker, daemon=True).start()
