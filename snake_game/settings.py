"""
Global configuration constants for the Snake game.

All tunable values (window size, speed, colors, database path ...) live here,
so the rest of the code never contains "magic numbers".
"""

from pathlib import Path

# --------------------------------------------------------------------------- #
# Window and grid
# --------------------------------------------------------------------------- #
WINDOW_TITLE = "Snake"
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
CELL_SIZE = 20

# Height of the information bar (score, player, speed) at the top of the window.
HUD_HEIGHT = 40

# Number of cells of the playing field (the HUD is not part of the field).
GRID_COLS = SCREEN_WIDTH // CELL_SIZE                    # 40 columns
GRID_ROWS = (SCREEN_HEIGHT - HUD_HEIGHT) // CELL_SIZE    # 28 rows

FPS = 60

# --------------------------------------------------------------------------- #
# Gameplay
# --------------------------------------------------------------------------- #
START_LENGTH = 3            # initial number of snake segments
START_SPEED = 8.0           # snake moves per second at game start
SPEED_INCREMENT = 0.4       # added to the speed every time food is eaten
MAX_SPEED = 22.0            # upper speed limit (moves per second)
FOOD_SCORE = 10             # points per eaten food

# --------------------------------------------------------------------------- #
# Highscores / database
# --------------------------------------------------------------------------- #
HIGHSCORE_LIMIT = 10        # number of entries shown in the highscore table
MAX_NAME_LENGTH = 12        # maximum length of a player name
DEFAULT_PLAYER_NAME = "Player"

# The database file is stored in the project root (next to main.py).
DB_PATH = Path(__file__).resolve().parent.parent / "snake_scores.db"

# --------------------------------------------------------------------------- #
# Music
# --------------------------------------------------------------------------- #
# Generated automatically on first start if missing.
MUSIC_PATH = Path(__file__).resolve().parent.parent / "assets" / "music.wav"
MUSIC_VOLUME = 0.45         # 0.0 - 1.0, sound effects stay louder

# --------------------------------------------------------------------------- #
# Fonts (first available system font is used)
# --------------------------------------------------------------------------- #
FONT_NAMES = "avenirnext,helveticaneue,segoeui,arial,dejavusans"

# --------------------------------------------------------------------------- #
# Colors (R, G, B)
# --------------------------------------------------------------------------- #
BG_TOP_COLOR = (18, 24, 38)
BG_BOTTOM_COLOR = (10, 14, 24)
GRID_TILE_ALPHA = 10                  # alpha of the light checkerboard tiles
HUD_BG_COLOR = (0, 0, 0, 110)         # RGBA, semi-transparent
ACCENT_COLOR = (80, 220, 140)         # green accent (lines, highlights)

SNAKE_HEAD_COLOR = (120, 240, 120)
SNAKE_TAIL_COLOR = (20, 130, 110)
SNAKE_DEAD_COLOR = (120, 120, 130)
EYE_WHITE_COLOR = (250, 250, 250)
EYE_PUPIL_COLOR = (20, 20, 30)

FOOD_COLOR = (240, 60, 70)
FOOD_HIGHLIGHT_COLOR = (255, 170, 170)
FOOD_STEM_COLOR = (110, 70, 40)
FOOD_LEAF_COLOR = (90, 200, 90)
FOOD_GLOW_COLOR = (255, 80, 90)

TEXT_COLOR = (235, 240, 250)
TEXT_DIM_COLOR = (140, 150, 170)
TEXT_SHADOW_COLOR = (0, 0, 0)
TEXT_DISABLED_COLOR = (80, 88, 105)
TITLE_COLOR = (130, 245, 150)
WARNING_COLOR = (255, 110, 110)
GOLD_COLOR = (255, 210, 80)
SILVER_COLOR = (200, 210, 225)
BRONZE_COLOR = (215, 140, 80)

PANEL_COLOR = (16, 20, 32, 215)       # RGBA background of overlay panels
PANEL_BORDER_COLOR = (80, 220, 140)
OVERLAY_DIM_COLOR = (0, 0, 0, 120)    # RGBA, darkens the game behind overlays
