"""Check player movement, state precedence and health limits."""

import pygame
import pytest

from voidbound.entities.player import Player, PlayerState


@pytest.mark.parametrize("fps", [30, 60, 144])
@pytest.mark.parametrize("direction", [(0, 0), (1, 0), (-1, 1)])
def test_distance_after_one_second(fps: int, direction: tuple[int, int]) -> None:
    """Compare one second of travel across frame rates and input directions."""
    bounds = pygame.Rect(0, 0, 960, 540)
    player = Player(pygame.Vector2(bounds.center))
    for _ in range(fps):
        player.move(pygame.Vector2(direction), 1 / fps, bounds)

    expected = player.speed if any(direction) else 0
    assert player.position.distance_to(bounds.center) == pytest.approx(expected)


def test_player_stays_visible() -> None:
    """Clamp the entire hitbox inside the room at opposite corners."""
    bounds = pygame.Rect(0, 0, 100, 100)
    player = Player(pygame.Vector2(bounds.center))
    player.move(pygame.Vector2(-1, -1), 1, bounds)
    assert player.position == (12, 12)
    player.move(pygame.Vector2(1, 1), 1, bounds)
    assert player.position == (88, 88)


def test_idle_player_keeps_last_facing_direction() -> None:
    """Preserve the last normalised heading when input stops."""
    bounds = pygame.Rect(0, 0, 960, 540)
    player = Player(pygame.Vector2(bounds.center))
    assert player.state == PlayerState.IDLE
    player.update(pygame.Vector2(-1, 1), 0.1, bounds)
    assert player.state == PlayerState.MOVING
    player.update(pygame.Vector2(), 0.1, bounds)
    assert player.state == PlayerState.IDLE
    assert player.facing == pygame.Vector2(-1, 1).normalize()


def test_damage_protection_expires_while_moving() -> None:
    """Ignore a second hit until the protection timer expires."""
    bounds = pygame.Rect(0, 0, 960, 540)
    player = Player(pygame.Vector2(bounds.center), invulnerability_duration=0.5)
    player.take_damage(10)
    player.update(pygame.Vector2(), 0.25, bounds)
    player.take_damage(20)
    assert player.health == 90
    assert player.state == PlayerState.HURT
    player.update(pygame.Vector2(1, 0), 0.25, bounds)
    assert player.state == PlayerState.MOVING
    player.take_damage(20)
    assert player.health == 70


def test_healing_respects_max_health() -> None:
    """Limit healing to the configured maximum HP."""
    player = Player(pygame.Vector2(), max_health=50)
    player.take_damage(20)
    player.heal(5)
    assert player.health == 35
    player.heal(100)
    assert player.health == 50


def test_dead_player_requires_respawn() -> None:
    """Require an explicit respawn before movement or healing can resume."""
    bounds = pygame.Rect(0, 0, 960, 540)
    player = Player(pygame.Vector2(bounds.center))
    player.take_damage(999)
    player.heal(10)
    player.update(pygame.Vector2(1, 0), 0.1, bounds)
    assert player.state == PlayerState.DEAD
    assert player.health == 0
    assert player.position == bounds.center

    player.respawn(pygame.Vector2(50, 50))
    assert player.position == (50, 50)
    assert player.health == player.max_health
    assert player.state == PlayerState.IDLE
    player.take_damage(5)
    assert player.health == player.max_health - 5
