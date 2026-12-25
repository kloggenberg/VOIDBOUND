"""Handle enemy movement, player detection and close-range attacks."""

from dataclasses import dataclass, field
from enum import StrEnum

import pygame

from voidbound.entities.player import Player
from voidbound.systems.collision import resolve_walls


class EnemyState(StrEnum):
    """Distinguish direct movement, AI actions, injury and death."""

    IDLE = "idle"
    MOVING = "moving"
    CHASE = "chase"
    ATTACK = "attack"
    HURT = "hurt"
    DEAD = "dead"


@dataclass
class Enemy:
    """Represent a room-local enemy with independent attack and damage timers.

    Attributes:
        position: Centre of the square hitbox in world pixels.
        speed: Travel speed in pixels per second.
        size: Hitbox side length in pixels.
        max_health: Starting health and upper limit for healing.
        health: Remaining hit points. Zero means dead.
        facing: Last nonzero direction of movement or aim, normalised.
        invulnerability_duration: Protection time in seconds after a nonlethal hit.
        invulnerability_remaining: Seconds before another hit can land.
        detection_radius: Euclidean pursuit range in pixels.
        attack_damage: Hit points requested per strike.
        attack_range: Maximum centre separation on each axis in pixels.
        attack_cooldown: Seconds between attack attempts.
        attack_remaining: Seconds until the next attack is available.
    """

    position: pygame.Vector2
    speed: float = 120.0  # Pixels per second
    size: int = 24
    max_health: int = 50
    invulnerability_duration: float = 0.2  # Seconds
    detection_radius: float = 192.0
    attack_damage: int = 10
    attack_range: float = 32.0
    attack_cooldown: float = 1.5
    attack_remaining: float = field(init=False, default=0.0)
    _attacking: bool = field(init=False, default=False)
    _chasing: bool = field(init=False, default=False)
    health: int = field(init=False)
    facing: pygame.Vector2 = field(init=False)
    invulnerability_remaining: float = field(init=False, default=0.0)
    _moving: bool = field(init=False, default=False)

    def __post_init__(self) -> None:
        """Initialise health, facing and behaviour flags at the supplied position."""
        self.respawn(self.position)

    @property
    def state(self) -> EnemyState:
        """Report death or injury before attack, chase and movement states."""
        if self.health == 0:
            return EnemyState.DEAD
        if self.invulnerability_remaining > 0:
            return EnemyState.HURT
        if self._attacking:
            return EnemyState.ATTACK
        if self._chasing:
            return EnemyState.CHASE
        return EnemyState.MOVING if self._moving else EnemyState.IDLE

    def take_damage(self, amount: int) -> None:
        """Apply positive damage to a living, vulnerable character.

        Args:
            amount: Hit points to subtract, clamped at zero remaining health.
        """
        if amount <= 0 or self.health == 0 or self.invulnerability_remaining > 0:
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
        self.attack_remaining = 0.0
        self._attacking = False
        self.facing = pygame.Vector2(0, 1)
        self.invulnerability_remaining = 0.0
        self._moving = False
        self._chasing = False

    def update_ai(
        self,
        player: Player,
        dt: float,
        bounds: pygame.Rect,
        walls: tuple[pygame.Rect, ...],
    ) -> None:
        """Choose melee or pursuit and advance the attack timer once.

        A solid tile across the line between centres blocks a strike. Each
        attempt consumes the cooldown even if the player is invulnerable.

        Args:
            player: Target in the same room.
            dt: Elapsed simulation time in seconds.
            bounds: Outer limits of the room in world pixels.
            walls: Solid rectangles that block movement.
        """
        self.attack_remaining = max(0.0, self.attack_remaining - dt)
        delta = player.position - self.position
        # Match the square hitboxes so diagonal contact is always in reach.
        in_reach = max(abs(delta.x), abs(delta.y)) <= self.attack_range
        if (
            not self.health
            or not player.health
            or not in_reach
            or any(wall.clipline(self.position, player.position) for wall in walls)
        ):
            self.pursue(player, dt, bounds, walls)
            return

        self.update(pygame.Vector2(), dt, bounds)
        if delta.length_squared():
            self.facing = delta.normalize()
        self._attacking = True
        # Treat tiny floating-point remainders as an expired cooldown.
        if self.attack_remaining <= 1e-9 and not self.invulnerability_remaining:
            player.take_damage(self.attack_damage)
            self.attack_remaining = self.attack_cooldown

    def pursue(
        self,
        player: Player,
        dt: float,
        bounds: pygame.Rect,
        walls: tuple[pygame.Rect, ...],
    ) -> None:
        """Approach a living target directly until the square hitboxes touch.

        Detection uses radial distance. Contact uses the larger axis gap.
        Walls can block direct pursuit because this step does no pathfinding.

        Args:
            player: Target in the same room.
            dt: Elapsed simulation time in seconds.
            bounds: Outer limits of the room in world pixels.
            walls: Solid rectangles that block movement.
        """
        self._attacking = False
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
        """Advance hit protection and move directly within room bounds.

        Args:
            direction: Movement input, or a zero vector to remain still.
            dt: Elapsed simulation time in seconds.
            bounds: Outer limits of the room in world pixels.
        """
        self.invulnerability_remaining = max(0.0, self.invulnerability_remaining - dt)
        self.move(direction, dt, bounds)

    def move(self, direction: pygame.Vector2, dt: float, bounds: pygame.Rect) -> None:
        """Clear AI actions and move using only the outer room bounds.

        Args:
            direction: Movement input, or a zero vector to remain still.
            dt: Elapsed simulation time in seconds.
            bounds: Outer limits of the room in world pixels.
        """
        self._chasing = False
        self._attacking = False
        self._advance(direction, self.speed * dt, bounds, ())

    def _advance(
        self,
        direction: pygame.Vector2,
        travel: float,
        bounds: pygame.Rect,
        walls: tuple[pygame.Rect, ...],
    ) -> None:
        """Apply a distance along a normalised heading and resolve collision.

        Args:
            direction: Heading to follow, or zero to retain the current facing.
            travel: Desired displacement length in pixels.
            bounds: Outer room rectangle.
            walls: Solid rectangles that block movement.
        """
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
