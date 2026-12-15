"""A single particle of a visual effect."""

import pygame


class Particle:
    """A small shrinking dot that flies away and fades out."""

    FRICTION = 0.92  # velocity multiplier per 1/60 s, slows the particle down

    def __init__(self, x: float, y: float, velocity_x: float, velocity_y: float,
                 color: tuple[int, int, int], lifetime: float, size: float):
        self.x = x
        self.y = y
        self.velocity_x = velocity_x
        self.velocity_y = velocity_y
        self.color = color
        self.lifetime = lifetime  # seconds until the particle disappears
        self.size = size          # start radius in pixels
        self.age = 0.0

    @property
    def is_alive(self) -> bool:
        """True while the particle has not reached the end of its lifetime."""
        return self.age < self.lifetime

    def update(self, dt: float) -> None:
        """Move the particle and let it age by `dt` seconds."""
        self.x += self.velocity_x * dt
        self.y += self.velocity_y * dt
        damping = self.FRICTION ** (dt * 60)
        self.velocity_x *= damping
        self.velocity_y *= damping
        self.age += dt

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the particle; it shrinks the older it gets."""
        remaining = 1.0 - self.age / self.lifetime
        radius = max(1, int(self.size * remaining))
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), radius)
