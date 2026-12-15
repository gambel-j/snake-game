"""The food the snake eats to grow."""

import random

from snake_game.settings import GRID_COLS, GRID_ROWS

Position = tuple[int, int]


class Food:
    """A single piece of food placed on a free grid cell."""

    def __init__(self, position: Position | None = None):
        self.position: Position | None = position

    def respawn(self, blocked_cells: set[Position]) -> bool:
        """
        Move the food to a random cell that is not blocked (e.g. by the snake).

        Returns False if there is no free cell left (the field is completely full).
        """
        free_cells = [
            (x, y)
            for x in range(GRID_COLS)
            for y in range(GRID_ROWS)
            if (x, y) not in blocked_cells
        ]
        if not free_cells:
            self.position = None
            return False
        self.position = random.choice(free_cells)
        return True
