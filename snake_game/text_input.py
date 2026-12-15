"""Keyboard text input used for entering the player name."""

import pygame


class TextInput:
    """Collects typed characters until the player presses Enter."""

    def __init__(self, max_length: int):
        self.max_length = max_length
        self.text = ""

    def set_text(self, text: str) -> None:
        """Pre-fill the input (e.g. with the last used name)."""
        self.text = text[: self.max_length]

    def handle_event(self, event: pygame.event.Event) -> bool:
        """
        Process a pygame event.

        Returns True when the player confirmed the input with Enter.
        """
        if event.type == pygame.TEXTINPUT:
            # TEXTINPUT delivers the typed characters (also umlauts etc.).
            for char in event.text:
                if not char.isprintable() or len(self.text) >= self.max_length:
                    continue
                if char.isspace() and not self.text:
                    continue  # no leading spaces
                self.text += char
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                return True
        return False
