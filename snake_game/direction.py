"""Movement directions of the snake."""

from enum import Enum


class Direction(Enum):
    """
    The four possible movement directions.

    Each value is a (dx, dy) tuple describing the step on the grid.
    The y axis points downwards, as in pygame.
    """

    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    @property
    def dx(self) -> int:
        """Horizontal step of this direction."""
        return self.value[0]

    @property
    def dy(self) -> int:
        """Vertical step of this direction."""
        return self.value[1]

    def is_opposite(self, other: "Direction") -> bool:
        """Return True if `other` points exactly the other way (e.g. LEFT vs RIGHT)."""
        return self.dx == -other.dx and self.dy == -other.dy
