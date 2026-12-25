"""Check direct enemy movement and health outside AI control."""

import pygame
import pytest

from voidbound.entities.enemy import Enemy, EnemyState


@pytest.mark.parametrize("fps", [30, 60, 144])
@pytest.mark.parametrize("direction", [(0, 0), (1, 0), (-1, 1)])
def test_distance_after_one_second(fps: int, direction: tuple[int, int]) -> None:
    """Compare one second of travel across frame rates and input directions."""
    bounds = pygame.Rect(0, 0, 960, 540)
    enemy = Enemy(pygame.Vector2(bounds.center))
    for _ in range(fps):
        enemy.move(pygame.Vector2(direction), 1 / fps, bounds)

    expected = enemy.speed if any(direction) else 0
    assert enemy.position.distance_to(bounds.center) == pytest.approx(expected)


def test_enemy_stays_visible() -> None:
    """Clamp the entire hitbox inside the room at opposite corners."""
    bounds = pygame.Rect(0, 0, 100, 100)
    enemy = Enemy(pygame.Vector2(bounds.center))
    enemy.move(pygame.Vector2(-1, -1), 1, bounds)
    assert enemy.position == (12, 12)
    enemy.move(pygame.Vector2(1, 1), 1, bounds)
    assert enemy.position == (88, 88)


def test_idle_enemy_keeps_last_facing_direction() -> None:
    """Preserve the last normalised heading when input stops."""
    bounds = pygame.Rect(0, 0, 960, 540)
    enemy = Enemy(pygame.Vector2(bounds.center))
    assert enemy.state == EnemyState.IDLE
    enemy.update(pygame.Vector2(-1, 1), 0.1, bounds)
    assert enemy.state == EnemyState.MOVING
    enemy.update(pygame.Vector2(), 0.1, bounds)
    assert enemy.state == EnemyState.IDLE
    assert enemy.facing == pygame.Vector2(-1, 1).normalize()


def test_damage_protection_expires_while_moving() -> None:
    """Ignore a second hit until the protection timer expires."""
    bounds = pygame.Rect(0, 0, 960, 540)
    enemy = Enemy(
        pygame.Vector2(bounds.center), max_health=100, invulnerability_duration=0.5
    )
    enemy.take_damage(10)
    enemy.update(pygame.Vector2(), 0.25, bounds)
    enemy.take_damage(20)
    assert enemy.health == 90
    assert enemy.state == EnemyState.HURT
    enemy.update(pygame.Vector2(1, 0), 0.25, bounds)
    assert enemy.state == EnemyState.MOVING
    enemy.take_damage(20)
    assert enemy.health == 70


def test_healing_respects_max_health() -> None:
    """Limit healing to the configured maximum HP."""
    enemy = Enemy(pygame.Vector2(), max_health=50)
    enemy.take_damage(20)
    enemy.heal(5)
    assert enemy.health == 35
    enemy.heal(100)
    assert enemy.health == 50


def test_dead_enemy_requires_respawn() -> None:
    """Require an explicit respawn before movement or healing can resume."""
    bounds = pygame.Rect(0, 0, 960, 540)
    enemy = Enemy(pygame.Vector2(bounds.center))
    enemy.take_damage(999)
    enemy.heal(10)
    enemy.update(pygame.Vector2(1, 0), 0.1, bounds)
    assert enemy.state == EnemyState.DEAD
    assert enemy.health == 0
    assert enemy.position == bounds.center

    enemy.respawn(pygame.Vector2(50, 50))
    assert enemy.position == (50, 50)
    assert enemy.health == enemy.max_health
    assert enemy.state == EnemyState.IDLE
    enemy.take_damage(5)
    assert enemy.health == enemy.max_health - 5
