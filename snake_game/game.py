"""
Main game class: owns the game loop and the state machine.

Flow:  MENU -> NAME_INPUT -> PLAYING <-> PAUSED -> GAME_OVER -> ...
"""

import pygame

from snake_game.database import ScoreDatabase
from snake_game.direction import Direction
from snake_game.food import Food
from snake_game.game_state import GameState
from snake_game.menu import Menu
from snake_game.music_player import MusicPlayer
from snake_game.particle_system import ParticleSystem
from snake_game.renderer import Renderer
from snake_game.settings import (
    DEFAULT_PLAYER_NAME, FOOD_COLOR, FOOD_SCORE, FPS, MAX_NAME_LENGTH, MAX_SPEED,
    SCREEN_HEIGHT, SCREEN_WIDTH, SNAKE_HEAD_COLOR, SPEED_INCREMENT, START_SPEED,
    WARNING_COLOR, WINDOW_TITLE,
)
from snake_game.snake import Snake
from snake_game.sound_manager import SoundManager
from snake_game.text_input import TextInput

# Key -> direction mapping. Arrow keys and WASD both work.
KEY_DIRECTIONS = {
    pygame.K_UP: Direction.UP,
    pygame.K_w: Direction.UP,
    pygame.K_DOWN: Direction.DOWN,
    pygame.K_s: Direction.DOWN,
    pygame.K_LEFT: Direction.LEFT,
    pygame.K_a: Direction.LEFT,
    pygame.K_RIGHT: Direction.RIGHT,
    pygame.K_d: Direction.RIGHT,
}


class Game:
    """Connects all parts of the game and runs the main loop."""

    def __init__(self):
        # Small audio buffer -> sound effects play without noticeable delay.
        pygame.mixer.pre_init(44100, -16, 2, 512)
        pygame.init()
        pygame.display.set_caption(WINDOW_TITLE)
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()

        # Helper objects.
        self.database = ScoreDatabase()
        self.renderer = Renderer(self.screen)
        self.sounds = SoundManager()
        self.music = MusicPlayer()
        self.particles = ParticleSystem()
        self.name_input = TextInput(MAX_NAME_LENGTH)
        self.menu = Menu([
            ("continue", "Continue"),
            ("new", "New Game"),
            ("highscores", "Highscores"),
            ("quit", "Quit"),
        ])

        # State of the game loop.
        self.state = GameState.MENU
        self.running = True
        self.elapsed_time = 0.0      # total running time, used for animations

        # State of the current round.
        self.player_name = ""        # empty until the player enters a name
        self.snake: Snake | None = None
        self.food: Food | None = None
        self.score = 0
        self.speed = START_SPEED
        self.move_timer = 0.0        # time collected since the last snake step
        self.pause_message = ""
        self.last_rank: int | None = None

        # Cached database values (avoid querying the database every frame).
        self.best_score = 0
        self.highscores: list = []
        self.highlight_rank: int | None = None

        self._refresh_menu()
        self.music.play()

    # ------------------------------------------------------------------ #
    # Main loop
    # ------------------------------------------------------------------ #
    def run(self) -> None:
        """Run the game until the window is closed."""
        try:
            while self.running:
                dt = self.clock.tick(FPS) / 1000.0  # seconds since last frame
                self.elapsed_time += dt
                for event in pygame.event.get():
                    self._handle_event(event)
                self._update(dt)
                self._draw()
                pygame.display.flip()
        finally:
            self.database.close()
            pygame.quit()

    # ------------------------------------------------------------------ #
    # Event handling (one method per state)
    # ------------------------------------------------------------------ #
    def _handle_event(self, event: pygame.event.Event) -> None:
        """Dispatch an event to the handler of the current state."""
        if event.type == pygame.QUIT:
            # Closing the window during a round saves it automatically.
            if self.state in (GameState.PLAYING, GameState.PAUSED):
                self._save_current_game()
            self.running = False
            return

        handlers = {
            GameState.MENU: self._handle_menu_event,
            GameState.NAME_INPUT: self._handle_name_input_event,
            GameState.PLAYING: self._handle_playing_event,
            GameState.PAUSED: self._handle_paused_event,
            GameState.GAME_OVER: self._handle_game_over_event,
            GameState.HIGHSCORES: self._handle_highscores_event,
        }
        handlers[self.state](event)

    def _handle_menu_event(self, event: pygame.event.Event) -> None:
        choice = self.menu.handle_event(event)
        if choice is None:
            return
        self.sounds.play("select")
        if choice == "continue":
            self._continue_saved_game()
        elif choice == "new":
            self.name_input.set_text(self.player_name)
            self.state = GameState.NAME_INPUT
        elif choice == "highscores":
            self._show_highscores(highlight_rank=None)
        elif choice == "quit":
            self.running = False

    def _handle_name_input_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._go_to_menu()
            return
        if self.name_input.handle_event(event):
            self.player_name = self.name_input.text.strip() or DEFAULT_PLAYER_NAME
            self.sounds.play("select")
            self._start_new_game()

    def _handle_playing_event(self, event: pygame.event.Event) -> None:
        if event.type != pygame.KEYDOWN:
            return
        if event.key in KEY_DIRECTIONS:
            self.snake.queue_direction(KEY_DIRECTIONS[event.key])
        elif event.key == pygame.K_SPACE:
            self._pause_game()
        elif event.key == pygame.K_ESCAPE:
            self._save_current_game()
            self._go_to_menu()

    def _handle_paused_event(self, event: pygame.event.Event) -> None:
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_SPACE:
            self.sounds.play("pause")
            self.music.play()
            self.state = GameState.PLAYING
        elif event.key == pygame.K_ESCAPE:
            self._save_current_game()
            self._go_to_menu()

    def _handle_game_over_event(self, event: pygame.event.Event) -> None:
        if event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            self._start_new_game()
        elif event.key == pygame.K_h:
            self._show_highscores(highlight_rank=self.last_rank)
        elif event.key == pygame.K_ESCAPE:
            self._go_to_menu()

    def _handle_highscores_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and event.key in (
                pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_BACKSPACE):
            self._go_to_menu()

    # ------------------------------------------------------------------ #
    # State transitions
    # ------------------------------------------------------------------ #
    def _refresh_menu(self) -> None:
        """Update cached values and the 'Continue' option from the database."""
        self.best_score = self.database.get_best_score()
        self.menu.set_option_enabled("continue", self.database.has_saved_game())

    def _go_to_menu(self) -> None:
        self._refresh_menu()
        self.particles.clear()
        self.music.play()
        self.state = GameState.MENU

    def _show_highscores(self, highlight_rank: int | None) -> None:
        self.highscores = self.database.get_top_scores()
        self.highlight_rank = highlight_rank
        self.state = GameState.HIGHSCORES

    def _start_new_game(self) -> None:
        """Reset everything and start a fresh round."""
        self.snake = Snake()
        self.food = Food()
        self.food.respawn(set(self.snake.body))
        self.score = 0
        self.speed = START_SPEED
        self.move_timer = 0.0
        self.last_rank = None
        self.particles.clear()
        # Only one game can be saved: a new round replaces the old save.
        self.database.delete_saved_game()
        self.music.play()
        self.state = GameState.PLAYING

    def _pause_game(self) -> None:
        """Pause and save the running game."""
        self._save_current_game()
        self.pause_message = "Game saved"
        self.sounds.play("pause")
        self.music.pause()
        self.state = GameState.PAUSED

    def _save_current_game(self) -> None:
        """Write the current round into the database so it can be continued later."""
        state = {
            "snake": self.snake.to_dict(),
            "food": list(self.food.position) if self.food.position else None,
        }
        self.database.save_game(self.player_name, self.score, self.speed, state)

    def _continue_saved_game(self) -> None:
        """Load the saved round; it starts paused so the player can get ready."""
        saved = self.database.load_game()
        if saved is None:
            self._refresh_menu()
            return
        self.player_name = saved["player_name"]
        self.score = saved["score"]
        self.speed = saved["speed"]
        self.snake = Snake.from_dict(saved["state"]["snake"])
        food_position = saved["state"]["food"]
        self.food = Food(tuple(food_position) if food_position else None)
        if self.food.position is None:
            self.food.respawn(set(self.snake.body))
        self.move_timer = 0.0
        self.particles.clear()
        self.music.pause()
        self.pause_message = f"Saved game loaded ({saved['saved_at'][:16]})"
        self.state = GameState.PAUSED

    def _game_over(self) -> None:
        """End the round: store the score and show the game over screen."""
        self.state = GameState.GAME_OVER
        self.music.stop()
        self.sounds.play("game_over")
        head_x, head_y = self.renderer.cell_center(self.snake.head)
        self.particles.emit(head_x, head_y, WARNING_COLOR, count=40, speed=260)

        self.database.delete_saved_game()
        self.last_rank = None
        if self.score > 0:
            entry_id = self.database.add_highscore(self.player_name, self.score)
            self.last_rank = self.database.get_rank(entry_id)
        self.best_score = self.database.get_best_score()

    # ------------------------------------------------------------------ #
    # Game logic
    # ------------------------------------------------------------------ #
    def _update(self, dt: float) -> None:
        """Advance animations and, while playing, the snake."""
        self.particles.update(dt)
        if self.state != GameState.PLAYING:
            return

        # The snake moves in fixed steps; the faster the speed, the shorter the step.
        self.move_timer += dt
        step_interval = 1.0 / self.speed
        while self.move_timer >= step_interval and self.state == GameState.PLAYING:
            self.move_timer -= step_interval
            self._step()

    def _step(self) -> None:
        """Move the snake one cell and handle collisions and eating."""
        self.snake.apply_queued_direction()
        next_head = self.snake.next_head()
        will_eat = next_head == self.food.position

        # Walls and the snake's own body are deadly.
        if not Snake.is_inside_field(next_head) or self.snake.collides_with_body(next_head, will_eat):
            self._game_over()
            return

        self.snake.move(grow=will_eat)
        if will_eat:
            self._eat_food()

    def _eat_food(self) -> None:
        """Increase score and speed, show an effect and place new food."""
        self.score += FOOD_SCORE
        self.speed = min(MAX_SPEED, self.speed + SPEED_INCREMENT)
        food_x, food_y = self.renderer.cell_center(self.food.position)
        self.particles.emit(food_x, food_y, FOOD_COLOR, count=14)
        self.particles.emit(food_x, food_y, SNAKE_HEAD_COLOR, count=8, speed=100)
        self.sounds.play("eat")

        if not self.food.respawn(set(self.snake.body)):
            # The snake fills the whole field - nothing left to eat.
            self._game_over()

    # ------------------------------------------------------------------ #
    # Drawing
    # ------------------------------------------------------------------ #
    def _draw(self) -> None:
        """Draw the current state."""
        if self.state == GameState.MENU:
            self.renderer.draw_menu(self.menu, self.best_score, self.elapsed_time)
        elif self.state == GameState.NAME_INPUT:
            self.renderer.draw_name_input(self.name_input, self.elapsed_time)
        elif self.state == GameState.HIGHSCORES:
            self.renderer.draw_highscores(self.highscores, self.highlight_rank)
        else:
            # PLAYING, PAUSED and GAME_OVER show the playing field.
            alive = self.state != GameState.GAME_OVER
            self.renderer.draw_game_background()
            self.renderer.draw_food(self.food, self.elapsed_time)
            self.renderer.draw_snake(self.snake, alive)
            self.particles.draw(self.screen)
            self.renderer.draw_hud(self.player_name, self.score, self.best_score, self.speed)
            if self.state == GameState.PAUSED:
                self.renderer.draw_pause_overlay(self.pause_message)
            elif self.state == GameState.GAME_OVER:
                self.renderer.draw_game_over_overlay(self.score, self.last_rank, self.elapsed_time)
