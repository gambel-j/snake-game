"""
Synthesizer for the game's background music.

The song is an original chiptune loop (A minor, 140 BPM, 16 bars) that is
generated note by note from the score below and written to a WAV file.
Only the Python standard library is used, so no extra packages are needed.
"""

import math
import random
import wave
from array import array
from pathlib import Path


class MusicGenerator:
    """Renders the background song into a 16-bit mono WAV file."""

    SAMPLE_RATE = 22050
    BPM = 140
    STEPS_PER_BAR = 16          # the score is written in 16th notes

    # Chord of every bar: (bass root, arpeggio notes).
    CHORDS = {
        "Am": ("A2", ("A4", "C5", "E5")),
        "F": ("F2", ("F4", "A4", "C5")),
        "C": ("C3", ("C4", "E4", "G4")),
        "G": ("G2", ("G4", "B4", "D5")),
        "Em": ("E2", ("E4", "G4", "B4")),
        "E": ("E2", ("E4", "G#4", "B4")),
    }

    # Part A (bars 1-8) and part B (bars 9-16).
    PROGRESSION = ["Am", "F", "C", "G", "Am", "F", "C", "G",
                   "F", "G", "Em", "Am", "F", "G", "E", "E"]

    # Lead melody: one list per bar, each entry is (note, length in 16ths).
    # None means a rest.
    MELODY = [
        # Part A
        [("A4", 2), ("C5", 2), ("E5", 2), ("A5", 2), ("G5", 2), ("E5", 2), ("C5", 2), ("E5", 2)],
        [("F5", 4), ("E5", 2), ("C5", 2), ("A4", 4), ("C5", 4)],
        [("G4", 2), ("C5", 2), ("E5", 2), ("G5", 2), ("E5", 4), ("D5", 2), ("C5", 2)],
        [("D5", 4), ("B4", 4), ("G4", 4), (None, 4)],
        [("A4", 2), ("C5", 2), ("E5", 2), ("A5", 2), ("B5", 2), ("A5", 2), ("G5", 2), ("E5", 2)],
        [("F5", 2), ("A5", 2), ("C6", 4), ("A5", 2), ("F5", 2), ("E5", 4)],
        [("E5", 2), ("G5", 2), ("C6", 2), ("G5", 2), ("E5", 2), ("D5", 2), ("C5", 4)],
        [("B4", 2), ("D5", 2), ("G5", 4), ("F5", 2), ("D5", 2), ("B4", 4)],
        # Part B
        [("C5", 6), ("A4", 2), ("C5", 4), ("F5", 4)],
        [("D5", 6), ("B4", 2), ("D5", 4), ("G5", 4)],
        [("E5", 4), ("G5", 4), ("B5", 4), ("G5", 4)],
        [("A5", 8), ("E5", 4), ("C5", 4)],
        [("F5", 2), ("E5", 2), ("F5", 2), ("A5", 2), ("C6", 4), ("A5", 4)],
        [("G5", 2), ("F5", 2), ("G5", 2), ("B5", 2), ("D6", 4), ("B5", 4)],
        [("G#5", 4), ("B5", 4), ("E6", 4), ("D6", 4)],
        [("B5", 4), ("G#5", 4), ("E5", 4), (None, 4)],
    ]

    NOTE_OFFSETS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}

    def __init__(self):
        self.step_samples = int(self.SAMPLE_RATE * 60 / self.BPM / 4)  # one 16th note
        self.total_samples = self.step_samples * self.STEPS_PER_BAR * len(self.PROGRESSION)
        self._buffer = [0.0] * self.total_samples
        self._random = random.Random(42)  # fixed seed -> identical drums every time

    # ------------------------------------------------------------------ #
    # Helpers
    # ------------------------------------------------------------------ #
    @classmethod
    def note_frequency(cls, note: str) -> float:
        """Convert a note name like 'A4' or 'G#5' into its frequency in Hz."""
        name, octave = note[:-1], int(note[-1])
        semitone = cls.NOTE_OFFSETS[name[0]] + (1 if name.endswith("#") else 0)
        midi_number = 12 * (octave + 1) + semitone
        return 440.0 * 2 ** ((midi_number - 69) / 12)

    def _add_tone(self, start: int, length: int, frequency: float, volume: float,
                  waveform: str, duty: float = 0.5) -> None:
        """Mix one note into the buffer with a short attack/release envelope."""
        attack = int(0.005 * self.SAMPLE_RATE)
        release = int(0.03 * self.SAMPLE_RATE)
        phase_step = frequency / self.SAMPLE_RATE
        phase = 0.0
        end = min(start + length, self.total_samples)
        for i in range(start, end):
            n = i - start
            # Envelope: quick fade in, slight decay, fade out at the end.
            envelope = min(1.0, n / attack) if attack else 1.0
            envelope *= 1.0 - 0.35 * (n / length)
            if length - n < release:
                envelope *= (length - n) / release
            if waveform == "pulse":
                value = 1.0 if phase < duty else -1.0
            else:  # triangle
                value = 4.0 * abs(phase - 0.5) - 1.0
            self._buffer[i] += value * volume * envelope
            phase = (phase + phase_step) % 1.0

    def _add_kick(self, start: int) -> None:
        """Bass drum: a sine wave that quickly drops in pitch."""
        length = int(0.12 * self.SAMPLE_RATE)
        phase = 0.0
        for n in range(min(length, self.total_samples - start)):
            progress = n / length
            frequency = 150 - 110 * progress
            phase += 2 * math.pi * frequency / self.SAMPLE_RATE
            self._buffer[start + n] += math.sin(phase) * 0.55 * (1 - progress) ** 2

    def _add_noise(self, start: int, duration: float, volume: float) -> None:
        """Snare / hi-hat: a burst of white noise that fades out."""
        length = int(duration * self.SAMPLE_RATE)
        for n in range(min(length, self.total_samples - start)):
            fade = 1 - n / length
            self._buffer[start + n] += self._random.uniform(-1, 1) * volume * fade * fade

    # ------------------------------------------------------------------ #
    # Song
    # ------------------------------------------------------------------ #
    def _render(self) -> None:
        """Write all instruments of all bars into the buffer."""
        bar_samples = self.step_samples * self.STEPS_PER_BAR
        for bar, chord_name in enumerate(self.PROGRESSION):
            bar_start = bar * bar_samples
            bass_root, arpeggio = self.CHORDS[chord_name]
            bass_frequency = self.note_frequency(bass_root)

            for step in range(self.STEPS_PER_BAR):
                step_start = bar_start + step * self.step_samples

                # Bass: eighth notes, jumping between root and octave.
                if step % 2 == 0:
                    octave = 2 if step % 4 == 2 else 1
                    self._add_tone(step_start, self.step_samples * 2 - 200,
                                   bass_frequency * octave, 0.30, "triangle")

                # Arpeggio: quiet 16th notes cycling through the chord.
                arp_note = arpeggio[step % len(arpeggio)]
                self._add_tone(step_start, self.step_samples - 100,
                               self.note_frequency(arp_note), 0.045, "pulse", duty=0.5)

                # Drums: kick on 1 and 3, snare on 2 and 4, hi-hat on 8ths.
                if step in (0, 8):
                    self._add_kick(step_start)
                if step in (4, 12):
                    self._add_noise(step_start, 0.12, 0.22)
                if step % 2 == 0:
                    self._add_noise(step_start, 0.03, 0.07)

            # Lead melody of this bar.
            position = bar_start
            for note, steps in self.MELODY[bar]:
                length = steps * self.step_samples
                if note is not None:
                    self._add_tone(position, length - 150, self.note_frequency(note),
                                   0.13, "pulse", duty=0.25)
                position += length

    def write_wav(self, path: Path) -> None:
        """Render the song and save it as WAV file."""
        # Every bar of the melody must be exactly one bar long.
        for bar in self.MELODY:
            assert sum(steps for _, steps in bar) == self.STEPS_PER_BAR
        self._render()

        # Normalize the loudness and convert to 16-bit integers.
        peak = max(abs(value) for value in self._buffer) or 1.0
        scale = 0.9 * 32767 / peak
        samples = array("h", (int(value * scale) for value in self._buffer))

        path.parent.mkdir(parents=True, exist_ok=True)
        with wave.open(str(path), "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(self.SAMPLE_RATE)
            wav_file.writeframes(samples.tobytes())
