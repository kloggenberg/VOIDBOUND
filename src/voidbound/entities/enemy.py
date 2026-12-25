from dataclasses import dataclass, field
from enum import StrEnum

import pygame

from voidbound.entities.player import Player
from voidbound.systems.collision import resolve_walls


class EnemyState(StrEnum):
    IDLE = "idle"
    MOVING = "moving"
    CHASE = "chase"
    HURT = "hurt"
    DEAD = "dead"


@dataclass
class Enemy:
    position: pygame.Vector2
    speed: float = 120.0  # Pixels per second
    size: int = 24
    max_health: int = 50
    invulnerability_duration: float = 0.2  # Seconds
    detection_radius: float = 192.0
    _chasing: bool = field(init=False, default=False)
    health: int = field(init=False)
    facing: pygame.Vector2 = field(init=False)
    invulnerability_remaining: float = field(init=False, default=0.0)
    _moving: bool = field(init=False, default=False)

    def __post_init__(self) -> None:
        self.respawn(self.position)

    @property
    def state(self) -> EnemyState:
        if self.health == 0:
            return EnemyState.DEAD
        if self.invulnerability_remaining > 0:
            return EnemyState.HURT
        if self._chasing:
            return EnemyState.CHASE
        return EnemyState.MOVING if self._moving else EnemyState.IDLE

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
        self._chasing = False

    def pursue(
        self,
        player: Player,
        dt: float,
        bounds: pygame.Rect,
        walls: tuple[pygame.Rect, ...],
    ) -> None:
        """Chase a living player within range, stopping at hitbox contact."""
        self.invulnerability_remaining = max(0.0, self.invulnerability_remaining - dt)
        delta = player.position - self.position
        distance = delta.length()
        separation = max(abs(delta.x), abs(delta.y))
        contact = (self.size + player.size) / 2
        if (
            self.health == 0
            or player.health == 0
            or distance > self.detection_radius
            or separation <= contact + 1e-6
        ):
            self._chasing = False
            self._moving = False
            return

        # Cap travel along the approach vector so even long frames end at contact.
        travel = distance * (separation - contact) / separation
        self._advance(delta, min(self.speed * dt, travel), bounds, walls)
        self._chasing = True

    def update(self, direction: pygame.Vector2, dt: float, bounds: pygame.Rect) -> None:
        self.invulnerability_remaining = max(0.0, self.invulnerability_remaining - dt)
        self.move(direction, dt, bounds)

    def move(self, direction: pygame.Vector2, dt: float, bounds: pygame.Rect) -> None:
        self._chasing = False
        self._advance(direction, self.speed * dt, bounds, ())

    def _advance(
        self,
        direction: pygame.Vector2,
        travel: float,
        bounds: pygame.Rect,
        walls: tuple[pygame.Rect, ...],
    ) -> None:
        if self.health == 0:
            return
        previous = self.position.copy()
        if direction.length_squared():
            self.facing = direction.normalize()
            self.position += self.facing * travel

        radius = self.size / 2
        self.position.x = max(
            bounds.left + radius, min(self.position.x, bounds.right - radius)
        )
        self.position.y = max(
            bounds.top + radius, min(self.position.y, bounds.bottom - radius)
        )
        resolve_walls(previous, self.position, self.size, walls)
        self._moving = self.position != previous
