# Snake (pygame + SQLite)

A classic Snake game written in Python with pygame. Highscores and a
resumable game are stored in a local SQLite database (`snake_scores.db`).

## Setup

Requires Python 3.10 or newer (the project venv uses 3.11).

```bash
pip install -r requirements.txt
python main.py
```

In PyCharm: open the terminal in the project, run `pip install -r requirements.txt`
(or install `pygame` via *Settings > Project > Python Interpreter*), then right click
`main.py` and choose *Run 'main'*.

## Controls

| Key                    | Action                              |
|------------------------|-------------------------------------|
| Arrow keys / W A S D   | Move the snake / navigate the menu  |
| Enter                  | Confirm                             |
| Space                  | Pause / resume (pausing saves)      |
| Esc                    | Save the game and back to the menu  |
| H (game over screen)   | Show highscores                     |

## Rules

* The field has 40 x 28 cells of 20 px (window 800 x 600, top 40 px is the info bar).
* Walls and the snake's own body are deadly.
* Every apple gives 10 points and makes the snake a bit faster.
* The top 10 scores are shown in the highscore table.
* A running game is saved when you pause, press Esc or close the window.
  Choose *Continue* in the menu to resume it. Only one game can be saved;
  starting a new game replaces it.

## Project structure

```
main.py                       entry point
requirements.txt
snake_game/
    settings.py               all constants (sizes, speed, colors, DB path)
    game.py                   Game: main loop and state machine
    game_state.py             GameState enum (menu, playing, paused, ...)
    direction.py              Direction enum
    snake.py                  Snake: movement, steering, collisions
    food.py                   Food: random placement
    database.py               ScoreDatabase: SQLite API (highscores + saved game)
    renderer.py               Renderer: all drawing
    menu.py                   Menu: keyboard menu
    menu_option.py            MenuOption: one menu entry
    text_input.py             TextInput: player name input
    particle.py               Particle: one effect particle
    particle_system.py        ParticleSystem: manages particles
    sound_manager.py          SoundManager: synthesized sound effects
    music_generator.py        MusicGenerator: composes/renders the background song
    music_player.py           MusicPlayer: loops the background music
assets/
    music.wav                 background song (re-generated if deleted)
```

## Music

The background music is an original chiptune loop (A minor, 140 BPM, 16 bars)
written as a note score in `music_generator.py`. It plays in the menu and during
the game, pauses with the game and fades out on game over. Delete
`assets/music.wav` after changing the score to render it again. The volume is
set with `MUSIC_VOLUME` in `settings.py`.

## Database

`snake_scores.db` is created automatically next to `main.py`.

* `highscores(id, player_name, score, created_at)`
* `saved_game(id = 1, player_name, score, speed, state_json, saved_at)`

Delete the file to reset all scores.
