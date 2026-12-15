"""Plays the looping background music."""

import pygame

from snake_game.music_generator import MusicGenerator
from snake_game.settings import MUSIC_PATH, MUSIC_VOLUME


class MusicPlayer:
    """
    Loads the background song and controls playback.

    If the WAV file is missing it is generated once by MusicGenerator
    (takes a few seconds) and reused on every later start.
    """

    def __init__(self):
        self.enabled = False
        self._paused = False
        self._playing = False   # True while the loop is running (not paused/stopped)
        try:
            if not MUSIC_PATH.exists():
                MusicGenerator().write_wav(MUSIC_PATH)
            pygame.mixer.music.load(str(MUSIC_PATH))
            pygame.mixer.music.set_volume(MUSIC_VOLUME)
            self.enabled = True
        except (pygame.error, OSError):
            # No audio device or file problem -> the game runs without music.
            self.enabled = False

    def play(self) -> None:
        """Start the endless loop, or resume it if it was paused."""
        if not self.enabled:
            return
        if self._paused:
            pygame.mixer.music.unpause()
            self._paused = False
        elif not self._playing:
            # Also restarts the song if it is still fading out after stop().
            pygame.mixer.music.play(loops=-1, fade_ms=800)
        self._playing = True

    def pause(self) -> None:
        """Pause the music (e.g. while the game is paused)."""
        if self.enabled and self._playing:
            pygame.mixer.music.pause()
            self._paused = True
            self._playing = False

    def stop(self, fade_ms: int = 600) -> None:
        """Fade the music out (e.g. on game over)."""
        if self.enabled:
            pygame.mixer.music.fadeout(fade_ms)
            self._paused = False
            self._playing = False
