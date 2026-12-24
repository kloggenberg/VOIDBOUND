from dataclasses import dataclass, field
from enum import StrEnum

import pygame

from voidbound.systems.collision import resolve_walls


class PlayerState(StrEnum):
    IDLE = "idle"
    MOVING = "moving"
    HURT = "hurt"
    DEAD = "dead"


@dataclass
class Player:
    position: pygame.Vector2
    speed: float = 240.0  # Pixels per second
    size: int = 24
    max_health: int = 100
    invulnerability_duration: float = 0.5  # Seconds
    health: int = field(init=False)
    facing: pygame.Vector2 = field(init=False)
    invulnerability_remaining: float = field(init=False, default=0.0)
    _moving: bool = field(init=False, default=False)

    def __post_init__(self) -> None:
        self.respawn(self.position)

    @property
    def state(self) -> PlayerState:
        if self.health == 0:
            return PlayerState.DEAD
        if self.invulnerability_remaining > 0:
            return PlayerState.HURT
        return PlayerState.MOVING if self._moving else PlayerState.IDLE

    def take_damage(self, amount: int) -> None:
        if amount <= 0 or self.health == 0 or self.invulnerability_remaining > 0:
            return
        self.health = max(0, self.health - amount)
        if self.health > 0:
            self.invulnerability_remaining = self.invulnerability_duration

    def heal(self, amount: int) -> None:
        if amount > 0 and self.health > 0:
            self.health = min(self.max_health, self.health + amount)

    def respawn(self, position: pygame.Vector2) -> None:
        self.position = position.copy()
        self.health = self.max_health
        self.facing = pygame.Vector2(0, 1)
        self.invulnerability_remaining = 0.0
        self._moving = False

    def update(
        self,
        direction: pygame.Vector2,
        dt: float,
        bounds: pygame.Rect,
        walls: tuple[pygame.Rect, ...] = (),
    ) -> None:
        self.invulnerability_remaining = max(0.0, self.invulnerability_remaining - dt)
        self.move(direction, dt, bounds, walls)

    def move(
        self,
        direction: pygame.Vector2,
        dt: float,
        bounds: pygame.Rect,
        walls: tuple[pygame.Rect, ...] = (),
    ) -> None:
        if self.health == 0:
            return
        previous = self.position.copy()
        if direction.length_squared():
            self.facing = direction.normalize()
            self.position += self.facing * self.speed * dt

        radius = self.size / 2
        self.position.x = max(
            bounds.left + radius, min(self.position.x, bounds.right - radius)
        )
        self.position.y = max(
            bounds.top + radius, min(self.position.y, bounds.bottom - radius)
        )
        resolve_walls(previous, self.position, self.size, walls)
        self._moving = self.position != previous
