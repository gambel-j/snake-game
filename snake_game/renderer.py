"""
Everything that is drawn on the screen.

The Renderer only reads game data, it never changes it. This keeps game logic
(game.py, snake.py ...) and graphics cleanly separated.
"""

import math

import pygame

from snake_game.food import Food
from snake_game.menu import Menu
from snake_game.settings import (
    ACCENT_COLOR, BG_BOTTOM_COLOR, BG_TOP_COLOR, BRONZE_COLOR, CELL_SIZE,
    EYE_PUPIL_COLOR, EYE_WHITE_COLOR, FONT_NAMES, FOOD_COLOR, FOOD_GLOW_COLOR,
    FOOD_HIGHLIGHT_COLOR, FOOD_LEAF_COLOR, FOOD_STEM_COLOR, GOLD_COLOR,
    GRID_COLS, GRID_ROWS, GRID_TILE_ALPHA, HIGHSCORE_LIMIT, HUD_BG_COLOR,
    HUD_HEIGHT, OVERLAY_DIM_COLOR, PANEL_BORDER_COLOR, PANEL_COLOR,
    SCREEN_HEIGHT, SCREEN_WIDTH, SILVER_COLOR, SNAKE_DEAD_COLOR,
    SNAKE_HEAD_COLOR, SNAKE_TAIL_COLOR, TEXT_COLOR, TEXT_DIM_COLOR,
    TEXT_DISABLED_COLOR, TEXT_SHADOW_COLOR, TITLE_COLOR, WARNING_COLOR,
)
from snake_game.snake import Snake
from snake_game.text_input import TextInput

Color = tuple[int, int, int]


class Renderer:
    """Draws the playing field, the snake, the food, the HUD and all screens."""

    def __init__(self, screen: pygame.Surface):
        self.screen = screen

        # Fonts in different sizes.
        self.font_title = pygame.font.SysFont(FONT_NAMES, 96, bold=True)
        self.font_large = pygame.font.SysFont(FONT_NAMES, 48, bold=True)
        self.font_medium = pygame.font.SysFont(FONT_NAMES, 30, bold=True)
        self.font_normal = pygame.font.SysFont(FONT_NAMES, 24)
        self.font_small = pygame.font.SysFont(FONT_NAMES, 18)

        # Backgrounds are rendered once and then only copied (fast).
        self.game_background = self._create_background(with_hud=True)
        self.menu_background = self._create_background(with_hud=False)

        # Cache for pre-rendered glow images (key: radius).
        self._glow_cache: dict[int, pygame.Surface] = {}

    # ------------------------------------------------------------------ #
    # Helpers
    # ------------------------------------------------------------------ #
    @staticmethod
    def lerp_color(start: Color, end: Color, t: float) -> Color:
        """Linear interpolation between two colors (t = 0 -> start, t = 1 -> end)."""
        return tuple(int(a + (b - a) * t) for a, b in zip(start, end))

    @staticmethod
    def cell_rect(position: tuple[int, int]) -> pygame.Rect:
        """Screen rectangle of a grid cell (the field starts below the HUD)."""
        x, y = position
        return pygame.Rect(x * CELL_SIZE, HUD_HEIGHT + y * CELL_SIZE, CELL_SIZE, CELL_SIZE)

    def cell_center(self, position: tuple[int, int]) -> tuple[int, int]:
        """Screen coordinates of the center of a grid cell."""
        return self.cell_rect(position).center

    def draw_text(self, text: str, font: pygame.font.Font, color: Color,
                  center: tuple[int, int], shadow: bool = True) -> pygame.Rect:
        """Draw text centered at `center`, optionally with a soft drop shadow."""
        if shadow:
            shadow_surface = font.render(text, True, TEXT_SHADOW_COLOR)
            shadow_surface.set_alpha(140)
            self.screen.blit(shadow_surface,
                             shadow_surface.get_rect(center=(center[0] + 2, center[1] + 3)))
        surface = font.render(text, True, color)
        rect = surface.get_rect(center=center)
        self.screen.blit(surface, rect)
        return rect

    def _draw_text_left(self, text: str, font: pygame.font.Font, color: Color,
                        midleft: tuple[int, int]) -> None:
        """Draw text whose left edge is at `midleft`."""
        surface = font.render(text, True, color)
        self.screen.blit(surface, surface.get_rect(midleft=midleft))

    def _draw_text_right(self, text: str, font: pygame.font.Font, color: Color,
                         midright: tuple[int, int]) -> None:
        """Draw text whose right edge is at `midright`."""
        surface = font.render(text, True, color)
        self.screen.blit(surface, surface.get_rect(midright=midright))

    def _get_glow(self, radius: int) -> pygame.Surface:
        """Return (and cache) a round, soft glow image with the given radius."""
        if radius not in self._glow_cache:
            glow = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            # Draw circles from outside to inside, getting more opaque.
            for r in range(radius, 0, -1):
                alpha = int(150 * (1 - r / radius) ** 2)
                pygame.draw.circle(glow, (*FOOD_GLOW_COLOR, alpha), (radius, radius), r)
            self._glow_cache[radius] = glow
        return self._glow_cache[radius]

    def _draw_panel(self, rect: pygame.Rect) -> None:
        """Draw a semi-transparent rounded panel with a colored border."""
        panel = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(panel, PANEL_COLOR, panel.get_rect(), border_radius=18)
        pygame.draw.rect(panel, PANEL_BORDER_COLOR, panel.get_rect(), width=2, border_radius=18)
        self.screen.blit(panel, rect)

    def _dim_screen(self) -> None:
        """Darken everything drawn so far (used behind overlays)."""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill(OVERLAY_DIM_COLOR)
        self.screen.blit(overlay, (0, 0))

    # ------------------------------------------------------------------ #
    # Background
    # ------------------------------------------------------------------ #
    def _create_background(self, with_hud: bool) -> pygame.Surface:
        """Render the vertical gradient, the checkerboard field and the HUD bar."""
        background = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))

        # Vertical color gradient.
        for y in range(SCREEN_HEIGHT):
            color = self.lerp_color(BG_TOP_COLOR, BG_BOTTOM_COLOR, y / SCREEN_HEIGHT)
            pygame.draw.line(background, color, (0, y), (SCREEN_WIDTH, y))

        # Subtle checkerboard pattern on the playing field.
        tile = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
        tile.fill((255, 255, 255, GRID_TILE_ALPHA))
        rows = GRID_ROWS if with_hud else SCREEN_HEIGHT // CELL_SIZE
        offset_y = HUD_HEIGHT if with_hud else 0
        for row in range(rows):
            for col in range(GRID_COLS):
                if (row + col) % 2 == 0:
                    background.blit(tile, (col * CELL_SIZE, offset_y + row * CELL_SIZE))

        # Dark HUD bar with an accent line below it.
        if with_hud:
            hud = pygame.Surface((SCREEN_WIDTH, HUD_HEIGHT), pygame.SRCALPHA)
            hud.fill(HUD_BG_COLOR)
            background.blit(hud, (0, 0))
            pygame.draw.line(background, ACCENT_COLOR, (0, HUD_HEIGHT - 1),
                             (SCREEN_WIDTH, HUD_HEIGHT - 1), 2)
        return background

    def draw_game_background(self) -> None:
        """Draw the background of the playing screen."""
        self.screen.blit(self.game_background, (0, 0))

    def draw_menu_background(self) -> None:
        """Draw the background of the menu screens."""
        self.screen.blit(self.menu_background, (0, 0))

    # ------------------------------------------------------------------ #
    # Game objects
    # ------------------------------------------------------------------ #
    def draw_snake(self, snake: Snake, alive: bool = True) -> None:
        """
        Draw the snake with a color gradient from head to tail.

        Neighbouring segments are joined by "connector" rectangles so the body
        looks like one continuous shape; the tail gets slightly thinner.
        """
        length = len(snake)
        # Draw from tail to head so the head is always on top.
        for index in range(length - 1, -1, -1):
            t = index / max(1, length - 1)          # 0 at head, 1 at tail
            if alive:
                color = self.lerp_color(SNAKE_HEAD_COLOR, SNAKE_TAIL_COLOR, t)
            else:
                color = SNAKE_DEAD_COLOR
            rect = self.cell_rect(snake.body[index])
            inset = 1 + int(3 * t)                  # thinner towards the tail

            # Connector to the next segment towards the head.
            if index > 0:
                previous_rect = self.cell_rect(snake.body[index - 1])
                connector = rect.union(previous_rect).inflate(-2 * inset - 2, -2 * inset - 2)
                pygame.draw.rect(self.screen, color, connector, border_radius=6)

            segment = rect.inflate(-2 * inset, -2 * inset)
            pygame.draw.rect(self.screen, color, segment, border_radius=7)

            # Light stripe on top of each segment gives a slight 3D effect.
            highlight = self.lerp_color(color, (255, 255, 255), 0.25)
            pygame.draw.rect(self.screen, highlight,
                             pygame.Rect(segment.x + 3, segment.y + 2, segment.width - 6, 3),
                             border_radius=2)

        self._draw_eyes(snake, alive)

    def _draw_eyes(self, snake: Snake, alive: bool) -> None:
        """Draw two eyes on the head, looking in the movement direction."""
        center_x, center_y = self.cell_center(snake.head)
        dx, dy = snake.direction.dx, snake.direction.dy
        # Perpendicular vector to place the eyes side by side.
        px, py = -dy, dx
        for side in (-1, 1):
            eye_x = center_x + dx * 3 + px * 5 * side
            eye_y = center_y + dy * 3 + py * 5 * side
            pygame.draw.circle(self.screen, EYE_WHITE_COLOR, (eye_x, eye_y), 4)
            if alive:
                pygame.draw.circle(self.screen, EYE_PUPIL_COLOR, (eye_x + dx, eye_y + dy), 2)
            else:
                # Dead snake: draw little crosses instead of pupils.
                for ox, oy in ((-2, -2), (2, -2)):
                    pygame.draw.line(self.screen, EYE_PUPIL_COLOR,
                                     (eye_x + ox, eye_y + oy), (eye_x - ox, eye_y - oy), 2)

    def draw_food(self, food: Food, time: float) -> None:
        """Draw the food as a small apple with a pulsing glow."""
        if food.position is None:
            return
        center_x, center_y = self.cell_center(food.position)

        # Pulsing glow behind the apple.
        glow_radius = int(CELL_SIZE * 0.95 + math.sin(time * 5) * 3)
        glow = self._get_glow(glow_radius)
        self.screen.blit(glow, glow.get_rect(center=(center_x, center_y)))

        # Apple body, highlight, stem and leaf.
        apple_radius = CELL_SIZE // 2 - 2
        pygame.draw.circle(self.screen, FOOD_COLOR, (center_x, center_y + 1), apple_radius)
        pygame.draw.circle(self.screen, FOOD_HIGHLIGHT_COLOR, (center_x - 3, center_y - 2), 2)
        pygame.draw.line(self.screen, FOOD_STEM_COLOR,
                         (center_x, center_y - apple_radius + 2), (center_x + 1, center_y - apple_radius - 2), 2)
        pygame.draw.ellipse(self.screen, FOOD_LEAF_COLOR,
                            pygame.Rect(center_x + 1, center_y - apple_radius - 3, 6, 4))

    def draw_hud(self, player_name: str, score: int, best_score: int, speed: float) -> None:
        """
        Draw the top bar: player name (left), score (center), speed and best score (right).

        Labels are drawn small and dim, the values large and bright.
        """
        middle_y = HUD_HEIGHT // 2

        # Left: player name.
        self._draw_label_value("PLAYER", player_name, (14, middle_y), align_right=False)

        # Center: current score.
        self.draw_text(f"SCORE  {score}", self.font_medium, TITLE_COLOR,
                       (SCREEN_WIDTH // 2, middle_y), shadow=False)

        # Right: speed (moves per second) and best score.
        speed_right = SCREEN_WIDTH - 14
        speed_width = self._draw_label_value("SPEED", f"{speed:.1f}", (speed_right, middle_y),
                                             align_right=True)
        self._draw_label_value("BEST", str(max(best_score, score)),
                               (speed_right - speed_width - 24, middle_y), align_right=True)

    def _draw_label_value(self, label: str, value: str, anchor: tuple[int, int],
                          align_right: bool) -> int:
        """
        Draw a small dim label followed by a bright value, e.g. "SPEED 9.2".

        `anchor` is the left (or right, if align_right) middle point.
        Returns the total width in pixels.
        """
        label_surface = self.font_small.render(label, True, TEXT_DIM_COLOR)
        value_surface = self.font_normal.render(value, True, TEXT_COLOR)
        gap = 8
        width = label_surface.get_width() + gap + value_surface.get_width()
        left = anchor[0] - width if align_right else anchor[0]
        self.screen.blit(label_surface, label_surface.get_rect(midleft=(left, anchor[1])))
        self.screen.blit(value_surface, value_surface.get_rect(
            midleft=(left + label_surface.get_width() + gap, anchor[1])))
        return width

    # ------------------------------------------------------------------ #
    # Screens and overlays
    # ------------------------------------------------------------------ #
    def draw_menu(self, menu: Menu, best_score: int, time: float) -> None:
        """Draw the start menu with an animated title."""
        self.draw_menu_background()

        # Title gently bobs up and down.
        title_y = 140 + int(math.sin(time * 2) * 6)
        self.draw_text("SNAKE", self.font_title, TITLE_COLOR, (SCREEN_WIDTH // 2, title_y))
        pygame.draw.line(self.screen, ACCENT_COLOR, (SCREEN_WIDTH // 2 - 140, title_y + 58),
                         (SCREEN_WIDTH // 2 + 140, title_y + 58), 3)

        # Menu entries; the selected one is shown in a highlighted pill.
        start_y = 290
        for index, option in enumerate(menu.options):
            y = start_y + index * 54
            if not option.enabled:
                color = TEXT_DISABLED_COLOR
            elif index == menu.selected_index:
                pill = pygame.Rect(0, 0, 300, 44)
                pill.center = (SCREEN_WIDTH // 2, y)
                pygame.draw.rect(self.screen, (40, 80, 60), pill, border_radius=22)
                pygame.draw.rect(self.screen, ACCENT_COLOR, pill, width=2, border_radius=22)
                color = TEXT_COLOR
            else:
                color = TEXT_DIM_COLOR
            self.draw_text(option.label, self.font_medium, color, (SCREEN_WIDTH // 2, y),
                           shadow=False)

        self.draw_text(f"Best score: {best_score}", self.font_small, GOLD_COLOR,
                       (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 70), shadow=False)
        self.draw_text("Arrows / W S to choose   ·   Enter to confirm", self.font_small,
                       TEXT_DIM_COLOR, (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 40), shadow=False)

    def draw_name_input(self, text_input: TextInput, time: float) -> None:
        """Draw the screen where the player types their name."""
        self.draw_menu_background()
        panel = pygame.Rect(0, 0, 520, 280)
        panel.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self._draw_panel(panel)

        self.draw_text("Enter your name", self.font_large, TITLE_COLOR, (panel.centerx, panel.y + 60))

        # Input box with blinking cursor.
        box = pygame.Rect(0, 0, 400, 56)
        box.center = (panel.centerx, panel.centery + 10)
        pygame.draw.rect(self.screen, (8, 10, 18), box, border_radius=12)
        pygame.draw.rect(self.screen, ACCENT_COLOR, box, width=2, border_radius=12)
        cursor = "|" if int(time * 2) % 2 == 0 else " "
        self.draw_text(text_input.text + cursor, self.font_medium, TEXT_COLOR, box.center, shadow=False)

        self.draw_text("Enter: start   ·   Esc: back", self.font_small, TEXT_DIM_COLOR,
                       (panel.centerx, panel.bottom - 40), shadow=False)

    def draw_pause_overlay(self, message: str) -> None:
        """Draw the pause screen on top of the (frozen) game."""
        self._dim_screen()
        panel = pygame.Rect(0, 0, 460, 230)
        panel.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + HUD_HEIGHT // 2)
        self._draw_panel(panel)
        self.draw_text("PAUSED", self.font_large, TITLE_COLOR, (panel.centerx, panel.y + 60))
        self.draw_text(message, self.font_normal, ACCENT_COLOR, (panel.centerx, panel.y + 120), shadow=False)
        self.draw_text("Space: resume   ·   Esc: save & menu", self.font_small, TEXT_DIM_COLOR,
                       (panel.centerx, panel.bottom - 40), shadow=False)

    def draw_game_over_overlay(self, score: int, rank: int | None, time: float) -> None:
        """Draw the game over screen with the final score and highscore rank."""
        self._dim_screen()
        panel = pygame.Rect(0, 0, 500, 300)
        panel.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + HUD_HEIGHT // 2)
        self._draw_panel(panel)

        self.draw_text("GAME OVER", self.font_large, WARNING_COLOR, (panel.centerx, panel.y + 60))
        self.draw_text(f"Score: {score}", self.font_medium, TEXT_COLOR, (panel.centerx, panel.y + 125))

        if rank is not None and rank <= HIGHSCORE_LIMIT:
            # Blinking highlight for a new highscore.
            text = "NEW BEST SCORE!" if rank == 1 else f"New highscore - rank #{rank}"
            pulse = (math.sin(time * 6) + 1) / 2
            color = self.lerp_color(GOLD_COLOR, (255, 255, 255), pulse * 0.5)
            self.draw_text(text, self.font_normal, color, (panel.centerx, panel.y + 175))

        self.draw_text("Enter: play again   ·   H: highscores   ·   Esc: menu",
                       self.font_small, TEXT_DIM_COLOR, (panel.centerx, panel.bottom - 36), shadow=False)

    def draw_highscores(self, highscores: list, highlight_rank: int | None) -> None:
        """Draw the highscore table (top 10)."""
        self.draw_menu_background()
        panel = pygame.Rect(0, 0, 620, 520)
        panel.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self._draw_panel(panel)

        self.draw_text("HIGHSCORES", self.font_large, TITLE_COLOR, (panel.centerx, panel.y + 50))

        # Column positions.
        rank_x, name_x = panel.x + 50, panel.x + 110
        score_x, date_x = panel.x + 400, panel.right - 40
        header_y = panel.y + 105
        self._draw_text_left("#", self.font_small, TEXT_DIM_COLOR, (rank_x, header_y))
        self._draw_text_left("NAME", self.font_small, TEXT_DIM_COLOR, (name_x, header_y))
        self._draw_text_right("SCORE", self.font_small, TEXT_DIM_COLOR, (score_x, header_y))
        self._draw_text_right("DATE", self.font_small, TEXT_DIM_COLOR, (date_x, header_y))
        pygame.draw.line(self.screen, TEXT_DISABLED_COLOR, (rank_x, header_y + 16),
                         (date_x, header_y + 16), 1)

        if not highscores:
            self.draw_text("No highscores yet - go play!", self.font_normal, TEXT_DIM_COLOR,
                           (panel.centerx, panel.centery), shadow=False)

        medal_colors = {1: GOLD_COLOR, 2: SILVER_COLOR, 3: BRONZE_COLOR}
        for index, row in enumerate(highscores):
            rank = index + 1
            y = header_y + 40 + index * 33
            if rank == highlight_rank:
                # Mark the entry that was just reached.
                bar = pygame.Rect(rank_x - 14, y - 15, date_x - rank_x + 28, 30)
                pygame.draw.rect(self.screen, (40, 80, 60), bar, border_radius=8)
            color = medal_colors.get(rank, TEXT_COLOR)
            self._draw_text_left(f"{rank}.", self.font_normal, color, (rank_x, y))
            self._draw_text_left(row["player_name"], self.font_normal, color, (name_x, y))
            self._draw_text_right(str(row["score"]), self.font_normal, color, (score_x, y))
            self._draw_text_right(row["created_at"][:10], self.font_small, TEXT_DIM_COLOR, (date_x, y))

        self.draw_text("Esc / Enter: back", self.font_small, TEXT_DIM_COLOR,
                       (panel.centerx, panel.bottom - 28), shadow=False)
