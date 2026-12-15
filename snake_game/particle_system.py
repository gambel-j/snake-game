"""Manages all active particles (e.g. the burst when food is eaten)."""

import math
import random

import pygame

from snake_game.particle import Particle


class ParticleSystem:
    """Creates, updates and draws a collection of particles."""

    def __init__(self):
        self._particles: list[Particle] = []

    def emit(self, x: float, y: float, color: tuple[int, int, int],
             count: int = 16, speed: float = 160.0) -> None:
        """Spawn `count` particles flying in random directions from (x, y)."""
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            velocity = random.uniform(0.3, 1.0) * speed
            self._particles.append(
                Particle(
                    x, y,
                    math.cos(angle) * velocity,
                    math.sin(angle) * velocity,
                    color,
                    lifetime=random.uniform(0.35, 0.7),
                    size=random.uniform(2.0, 4.5),
                )
            )

    def update(self, dt: float) -> None:
        """Update all particles and remove the dead ones."""
        for particle in self._particles:
            particle.update(dt)
        self._particles = [p for p in self._particles if p.is_alive]

    def draw(self, surface: pygame.Surface) -> None:
        """Draw all particles."""
        for particle in self._particles:
            particle.draw(surface)

    def clear(self) -> None:
        """Remove all particles immediately."""
        self._particles.clear()
