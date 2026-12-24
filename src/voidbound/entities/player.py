from dataclasses import dataclass

import pygame


@dataclass
class Player:
    position: pygame.Vector2
    speed: float = 240.0  # Pixels per second
    size: int = 24

    def move(self, direction: pygame.Vector2, dt: float, bounds: pygame.Rect) -> None:
        if direction.length_squared():
            self.position += direction.normalize() * self.speed * dt

        radius = self.size / 2
        self.position.x = max(
            bounds.left + radius, min(self.position.x, bounds.right - radius)
        )
        self.position.y = max(
            bounds.top + radius, min(self.position.y, bounds.bottom - radius)
        )
