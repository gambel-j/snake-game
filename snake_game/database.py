"""
SQLite database API of the game.

This module is the only place that talks to the database. It stores
  * the highscore list and
  * one saved (resumable) game.
"""

import json
import sqlite3
from pathlib import Path

from snake_game.settings import DB_PATH, HIGHSCORE_LIMIT


class ScoreDatabase:
    """Small wrapper around an SQLite database for highscores and saved games."""

    def __init__(self, db_path: Path | str = DB_PATH):
        self._connection = sqlite3.connect(str(db_path))
        # Rows can be accessed by column name, e.g. row["score"].
        self._connection.row_factory = sqlite3.Row
        self._create_tables()

    # ------------------------------------------------------------------ #
    # Setup
    # ------------------------------------------------------------------ #
    def _create_tables(self) -> None:
        """Create the tables if they do not exist yet."""
        with self._connection:
            self._connection.execute(
                """
                CREATE TABLE IF NOT EXISTS highscores (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    player_name TEXT    NOT NULL,
                    score       INTEGER NOT NULL,
                    created_at  TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
                )
                """
            )
            # The CHECK constraint guarantees that only one saved game exists.
            self._connection.execute(
                """
                CREATE TABLE IF NOT EXISTS saved_game (
                    id          INTEGER PRIMARY KEY CHECK (id = 1),
                    player_name TEXT    NOT NULL,
                    score       INTEGER NOT NULL,
                    speed       REAL    NOT NULL,
                    state_json  TEXT    NOT NULL,
                    saved_at    TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
                )
                """
            )

    # ------------------------------------------------------------------ #
    # Highscores
    # ------------------------------------------------------------------ #
    def add_highscore(self, player_name: str, score: int) -> int:
        """Store a finished game and return the id of the new row."""
        with self._connection:
            cursor = self._connection.execute(
                "INSERT INTO highscores (player_name, score) VALUES (?, ?)",
                (player_name, score),
            )
        return cursor.lastrowid

    def get_top_scores(self, limit: int = HIGHSCORE_LIMIT) -> list[sqlite3.Row]:
        """
        Return the best scores, highest first.

        Each row has the columns `player_name`, `score` and `created_at`.
        On equal scores the older entry ranks higher.
        """
        cursor = self._connection.execute(
            """
            SELECT player_name, score, created_at
            FROM highscores
            ORDER BY score DESC, id ASC
            LIMIT ?
            """,
            (limit,),
        )
        return cursor.fetchall()

    def get_best_score(self) -> int:
        """Return the highest score ever reached (0 if there is none)."""
        row = self._connection.execute("SELECT MAX(score) AS best FROM highscores").fetchone()
        return row["best"] or 0

    def get_rank(self, entry_id: int) -> int:
        """Return the 1-based rank of a highscore entry (same ordering as get_top_scores)."""
        row = self._connection.execute(
            """
            SELECT COUNT(*) + 1 AS rank
            FROM highscores AS other, highscores AS entry
            WHERE entry.id = ?
              AND (other.score > entry.score
                   OR (other.score = entry.score AND other.id < entry.id))
            """,
            (entry_id,),
        ).fetchone()
        return row["rank"]

    # ------------------------------------------------------------------ #
    # Saved game
    # ------------------------------------------------------------------ #
    def save_game(self, player_name: str, score: int, speed: float, state: dict) -> None:
        """Store the running game. An existing saved game is overwritten."""
        with self._connection:
            self._connection.execute(
                """
                INSERT OR REPLACE INTO saved_game (id, player_name, score, speed, state_json, saved_at)
                VALUES (1, ?, ?, ?, ?, datetime('now', 'localtime'))
                """,
                (player_name, score, speed, json.dumps(state)),
            )

    def load_game(self) -> dict | None:
        """
        Return the saved game as dictionary or None if nothing is saved.

        Keys: player_name, score, speed, state, saved_at.
        """
        row = self._connection.execute("SELECT * FROM saved_game WHERE id = 1").fetchone()
        if row is None:
            return None
        return {
            "player_name": row["player_name"],
            "score": row["score"],
            "speed": row["speed"],
            "state": json.loads(row["state_json"]),
            "saved_at": row["saved_at"],
        }

    def has_saved_game(self) -> bool:
        """Return True if a resumable game exists."""
        row = self._connection.execute("SELECT 1 FROM saved_game WHERE id = 1").fetchone()
        return row is not None

    def delete_saved_game(self) -> None:
        """Remove the saved game (e.g. after game over or when a new game starts)."""
        with self._connection:
            self._connection.execute("DELETE FROM saved_game")

    # ------------------------------------------------------------------ #
    # Cleanup
    # ------------------------------------------------------------------ #
    def close(self) -> None:
        """Close the database connection."""
        self._connection.close()
