"""Track player health, facing and collision-aware movement."""

from dataclasses import dataclass, field
from enum import StrEnum

import pygame

from voidbound.systems.collision import resolve_walls
from voidbound.systems.dash import Dash
from voidbound.systems.weapons import Loadout


class PlayerState(StrEnum):
    """Describe the player condition used by gameplay and presentation."""

    IDLE = "idle"
    MOVING = "moving"
    HURT = "hurt"
    DEAD = "dead"


@dataclass
class Player:
    """Represent the character owned by the current run.

    Attributes:
        position: Centre of the square hitbox in world pixels.
        speed: Travel speed in pixels per second.
        size: Hitbox side length in pixels.
        max_health: Starting health and upper limit for healing.
        loadout: Equipped weapons and their independent cooldowns.
        health: Remaining hit points. Zero means dead.
        facing: Last normalised movement input.
        aim_dir: Last valid world-space aim, independent of movement.
        dash: Burst direction, cooldown and damage protection.
        invulnerability_duration: Protection time in seconds after a nonlethal hit.
        invulnerability_remaining: Seconds before another hit can land.
    """

    position: pygame.Vector2
    speed: float = 240.0  # Pixels per second
    size: int = 24
    max_health: int = 100
    invulnerability_duration: float = 0.5  # Seconds
    health: int = field(init=False)
    loadout: Loadout = field(init=False)
    facing: pygame.Vector2 = field(init=False)
    aim_dir: pygame.Vector2 = field(init=False)
    dash: Dash = field(init=False)
    invulnerability_remaining: float = field(init=False, default=0.0)
    _moving: bool = field(init=False, default=False)

    def __post_init__(self) -> None:
        """Initialise derived fields through the same reset used for respawning."""
        self.respawn(self.position)

    @property
    def state(self) -> PlayerState:
        """Report death first, then hit protection, then actual movement."""
        if self.health == 0:
            return PlayerState.DEAD
        if self.invulnerability_remaining > 0:
            return PlayerState.HURT
        return PlayerState.MOVING if self._moving else PlayerState.IDLE

    def take_damage(self, amount: int) -> None:
        """Apply positive damage to a living, vulnerable character.

        Args:
            amount: Hit points to subtract, clamped at zero remaining health.
        """
        if (
            amount <= 0
            or self.health == 0
            or self.invulnerability_remaining > 0
            or self.dash.protected
        ):
            return
        self.health = max(0, self.health - amount)
        if self.health > 0:
            self.invulnerability_remaining = self.invulnerability_duration

    def heal(self, amount: int) -> None:
        """Restore health up to the maximum without reviving the dead.

        Args:
            amount: Hit points to restore. Nonpositive values are ignored.
        """
        if amount > 0 and self.health > 0:
            self.health = min(self.max_health, self.health + amount)

    def respawn(self, position: pygame.Vector2) -> None:
        """Restore full health, reset combat and movement state and face down.

        Args:
            position: World-space spawn centre copied into a new vector.
        """
        self.position = position.copy()
        self.health = self.max_health
        self.loadout = Loadout()
        self.facing = pygame.Vector2(0, 1)
        self.aim_dir = self.facing.copy()
        self.dash = Dash()
        self.invulnerability_remaining = 0.0
        self._moving = False

    def aim_at(self, target: pygame.Vector2) -> None:
        """Keep the last heading when the target coincides with the player."""
        delta = target - self.position
        if delta.length_squared() > 1e-8:
            self.aim_dir = delta.normalize()

    def update(
        self,
        direction: pygame.Vector2,
        dt: float,
        bounds: pygame.Rect,
        walls: tuple[pygame.Rect, ...] = (),
    ) -> None:
        """Advance hit protection and process one movement tick.

        Args:
            direction: Movement input, or a zero vector to remain still.
            dt: Elapsed simulation time in seconds.
            bounds: Outer limits of the room in world pixels.
            walls: Solid rectangles that block movement.
        """
        self.invulnerability_remaining = max(0.0, self.invulnerability_remaining - dt)
        self.loadout.advance(dt)
        self.move(direction, dt, bounds, walls)

    def move(
        self,
        direction: pygame.Vector2,
        dt: float,
        bounds: pygame.Rect,
        walls: tuple[pygame.Rect, ...] = (),
    ) -> None:
        """Move at constant speed and resolve bounds and walls.

        Facing follows input even when a wall blocks travel. Movement state
        depends on the final displacement.

        Args:
            direction: Movement input, or a zero vector to remain still.
            dt: Elapsed simulation time in seconds.
            bounds: Outer limits of the room in world pixels.
            walls: Solid rectangles that block movement.
        """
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
