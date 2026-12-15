"""States of the game's state machine."""

from enum import Enum, auto


class GameState(Enum):
    """All screens / modes the game can be in."""

    MENU = auto()          # start menu
    NAME_INPUT = auto()    # player enters their name before a new game
    PLAYING = auto()       # snake is moving
    PAUSED = auto()        # game is paused (and saved)
    GAME_OVER = auto()     # snake died, score was stored
    HIGHSCORES = auto()    # highscore table
