"""A single entry of a menu."""

from dataclasses import dataclass


@dataclass
class MenuOption:
    """One entry of the menu."""

    key: str          # internal identifier, returned when selected
    label: str        # text shown on screen
    enabled: bool = True
