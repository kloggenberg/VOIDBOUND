"""Check pursuit independently of melee damage."""

import pygame
import pytest

from voidbound.entities.enemy import Enemy, EnemyState
from voidbound.entities.player import Player

BOUNDS = pygame.Rect(0, 0, 640, 360)


def test_chase_starts_and_stops_at_detection_radius() -> None:
    """Use radial distance to start pursuit and disengage beyond detection."""
    enemy = Enemy(pygame.Vector2(100, 100), detection_radius=100)
    player = Player(pygame.Vector2(200, 100))
    enemy.pursue(player, 0.25, BOUNDS, ())
    assert enemy.state == EnemyState.CHASE
    assert enemy.position == (130, 100)
    player.position.update(230, 110)
    enemy.pursue(player, 0.25, BOUNDS, ())
    assert enemy.state == EnemyState.IDLE
    assert enemy.position == (130, 100)


@pytest.mark.parametrize("y", [100, 200])
def test_pursuit_stops_at_contact_without_damage(y: int) -> None:
    """Stop at axis or corner contact even when a step would overshoot."""
    enemy = Enemy(pygame.Vector2(100, 100))
    player = Player(pygame.Vector2(200, y))
    enemy.pursue(player, 2, BOUNDS, ())
    assert enemy.position.x == pytest.approx(176)
    enemy.pursue(player, 0.1, BOUNDS, ())
    assert enemy.state == EnemyState.IDLE
    assert player.health == player.max_health


def test_pursuit_respects_solid_tiles() -> None:
    """Block a long pursuit step at the near side of a solid tile."""
    enemy = Enemy(pygame.Vector2(100, 100))
    player = Player(pygame.Vector2(240, 100))
    enemy.pursue(player, 2, BOUNDS, (pygame.Rect(160, 96, 32, 32),))
    assert enemy.position == (148, 100)


def test_dead_enemy_cannot_chase() -> None:
    """Keep a defeated enemy stationary even with a nearby target."""
    enemy = Enemy(pygame.Vector2(100, 100))
    enemy.take_damage(enemy.health)
    enemy.pursue(Player(pygame.Vector2(200, 100)), 1, BOUNDS, ())
    assert enemy.position == (100, 100)
    assert enemy.state == EnemyState.DEAD
