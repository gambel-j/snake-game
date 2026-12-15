"""
Entry point of the Snake game.

Run this file (e.g. in PyCharm: right click -> Run 'main') to start the game.
"""

from snake_game.game import Game


def main() -> None:
    """Create the game and start the main loop."""
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
