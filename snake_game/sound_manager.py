"""
Simple sound effects.

The sounds are synthesized at start-up, so no audio files are needed.
If no audio device is available, the game simply runs silently.
"""

import math
from array import array

import pygame


class SoundManager:
    """Creates and plays the game's sound effects."""

    VOLUME = 0.35

    def __init__(self):
        self._sounds: dict[str, pygame.mixer.Sound] = {}
        self.enabled = False
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            mixer_info = pygame.mixer.get_init()
            # Only signed 16-bit audio is supported by the synthesizer below.
            if mixer_info and mixer_info[1] == -16:
                self._create_sounds()
                self.enabled = True
        except pygame.error:
            # No sound device (e.g. in a remote session) -> play nothing.
            self.enabled = False

    def _create_sounds(self) -> None:
        """Synthesize all sound effects."""
        self._sounds["eat"] = self._make_tone(520, 1040, 0.09)
        self._sounds["select"] = self._make_tone(660, 880, 0.06)
        self._sounds["pause"] = self._make_tone(440, 440, 0.08)
        self._sounds["game_over"] = self._make_tone(420, 90, 0.6)

    def _make_tone(self, start_frequency: float, end_frequency: float,
                   duration: float) -> pygame.mixer.Sound:
        """
        Create a short tone that glides from start to end frequency.

        The tone fades out linearly, which avoids clicking noises.
        """
        sample_rate, _, channels = pygame.mixer.get_init()
        sample_count = int(sample_rate * duration)
        samples = array("h")
        phase = 0.0
        for i in range(sample_count):
            progress = i / sample_count
            frequency = start_frequency + (end_frequency - start_frequency) * progress
            phase += 2 * math.pi * frequency / sample_rate
            envelope = 1.0 - progress
            # Mix of sine and a bit of its 2nd harmonic for a "retro" sound.
            wave = 0.8 * math.sin(phase) + 0.2 * math.sin(2 * phase)
            value = int(32767 * self.VOLUME * envelope * wave)
            # Write the same value to every channel (mono or stereo).
            for _ in range(channels):
                samples.append(value)
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def play(self, name: str) -> None:
        """Play the sound with the given name (if sound is available)."""
        if self.enabled and name in self._sounds:
            self._sounds[name].play()
