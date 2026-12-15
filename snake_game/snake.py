"""The snake controlled by the player."""

from snake_game.direction import Direction
from snake_game.settings import GRID_COLS, GRID_ROWS, START_LENGTH

# Type alias for a grid position (column, row).
Position = tuple[int, int]


class Snake:
    """
    The snake, stored as a list of grid positions.

    `body[0]` is the head, `body[-1]` is the tail end.
    """

    # Maximum number of buffered direction changes. Buffering lets the player
    # press two keys quickly (e.g. UP then LEFT) within a single game step.
    MAX_QUEUED_DIRECTIONS = 2

    def __init__(self, body: list[Position] | None = None,
                 direction: Direction = Direction.RIGHT):
        if body is None:
            # Start in the middle of the field, pointing to the right.
            start_x = GRID_COLS // 2
            start_y = GRID_ROWS // 2
            body = [(start_x - i, start_y) for i in range(START_LENGTH)]
        self.body: list[Position] = list(body)
        self.direction = direction
        self._direction_queue: list[Direction] = []

    # ------------------------------------------------------------------ #
    # Properties
    # ------------------------------------------------------------------ #
    @property
    def head(self) -> Position:
        """Position of the snake's head."""
        return self.body[0]

    def __len__(self) -> int:
        return len(self.body)

    # ------------------------------------------------------------------ #
    # Steering
    # ------------------------------------------------------------------ #
    def queue_direction(self, new_direction: Direction) -> None:
        """
        Remember a direction change requested by the player.

        Changes into the opposite direction (which would kill the snake
        instantly) and duplicates are ignored.
        """
        last = self._direction_queue[-1] if self._direction_queue else self.direction
        if new_direction == last or new_direction.is_opposite(last):
            return
        if len(self._direction_queue) < self.MAX_QUEUED_DIRECTIONS:
            self._direction_queue.append(new_direction)

    def apply_queued_direction(self) -> None:
        """Take the next buffered direction change (if any) for the coming step."""
        if self._direction_queue:
            self.direction = self._direction_queue.pop(0)

    # ------------------------------------------------------------------ #
    # Movement and collision
    # ------------------------------------------------------------------ #
    def next_head(self) -> Position:
        """Position the head will have after the next step."""
        x, y = self.head
        return x + self.direction.dx, y + self.direction.dy

    def move(self, grow: bool = False) -> None:
        """
        Move the snake one cell in its current direction.

        If `grow` is True the tail is kept, so the snake becomes one segment longer.
        """
        self.body.insert(0, self.next_head())
        if not grow:
            self.body.pop()

    @staticmethod
    def is_inside_field(position: Position) -> bool:
        """Return True if the position lies inside the playing field."""
        x, y = position
        return 0 <= x < GRID_COLS and 0 <= y < GRID_ROWS

    def collides_with_body(self, position: Position, will_grow: bool = False) -> bool:
        """
        Return True if `position` hits the snake's body.

        When the snake does not grow, its tail moves away in the same step,
        so the current tail cell is not considered an obstacle.
        """
        obstacles = self.body if will_grow else self.body[:-1]
        return position in obstacles

    def occupies(self, position: Position) -> bool:
        """Return True if any segment is on the given position."""
        return position in self.body

    # ------------------------------------------------------------------ #
    # Serialization (used for saving / loading a running game)
    # ------------------------------------------------------------------ #
    def to_dict(self) -> dict:
        """Convert the snake into a JSON-friendly dictionary."""
        return {
            "body": [list(segment) for segment in self.body],
            "direction": self.direction.name,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Snake":
        """Create a snake from a dictionary produced by `to_dict`."""
        body = [tuple(segment) for segment in data["body"]]
        return cls(body=body, direction=Direction[data["direction"]])
