"""Keyboard controlled menu (used as start menu)."""

import pygame

from snake_game.menu_option import MenuOption


class Menu:
    """A vertical list of options that can be navigated with arrows or W/S."""

    UP_KEYS = (pygame.K_UP, pygame.K_w)
    DOWN_KEYS = (pygame.K_DOWN, pygame.K_s)
    # Only Enter selects: Space would also produce a text input event that
    # would end up in the name input of the next screen.
    SELECT_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER)

    def __init__(self, options: list[tuple[str, str]]):
        self.options = [MenuOption(key, label) for key, label in options]
        self.selected_index = 0

    def set_option_enabled(self, key: str, enabled: bool) -> None:
        """Enable or disable an option (disabled options cannot be selected)."""
        for option in self.options:
            if option.key == key:
                option.enabled = enabled
        self.reset_selection()

    def reset_selection(self) -> None:
        """Select the first enabled option."""
        self.selected_index = 0
        if not self.options[0].enabled:
            self._move_selection(1)

    def _move_selection(self, step: int) -> None:
        """Move the selection by `step`, skipping disabled options (wraps around)."""
        for _ in range(len(self.options)):
            self.selected_index = (self.selected_index + step) % len(self.options)
            if self.options[self.selected_index].enabled:
                return

    def handle_event(self, event: pygame.event.Event) -> str | None:
        """Process a key press. Returns the key of the chosen option, otherwise None."""
        if event.type != pygame.KEYDOWN:
            return None
        if event.key in self.UP_KEYS:
            self._move_selection(-1)
        elif event.key in self.DOWN_KEYS:
            self._move_selection(1)
        elif event.key in self.SELECT_KEYS:
            return self.options[self.selected_index].key
        return None
