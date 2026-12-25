"""Check melee reach, attack timing and target protection."""

import pygame
import pytest

from voidbound.entities.enemy import Enemy, EnemyState
from voidbound.entities.player import Player

BOUNDS = pygame.Rect(0, 0, 640, 360)


@pytest.mark.parametrize("y", [100, 132])
def test_attack_at_edge_of_reach_and_repeat_after_cooldown(y: int) -> None:
    """Include the diagonal reach boundary and enforce time between hits."""
    player = Player(pygame.Vector2(132, y))
    enemy = Enemy(pygame.Vector2(100, 100))
    enemy.update_ai(player, 0.016, BOUNDS, ())
    assert enemy.state == EnemyState.ATTACK
    assert enemy.position == (100, 100)
    assert player.health == 90

    player.update(pygame.Vector2(), 1.4, BOUNDS)
    enemy.update_ai(player, 1.4, BOUNDS, ())
    assert player.health == 90
    enemy.update_ai(player, 0.1, BOUNDS, ())
    assert player.health == 80


def test_simultaneous_attacks_respect_player_invulnerability() -> None:
    """Apply one hit when two enemies strike during the same tick."""
    player = Player(pygame.Vector2(100, 100))
    for x in (70, 130):
        Enemy(pygame.Vector2(x, 100)).update_ai(player, 0.016, BOUNDS, ())
    assert player.health == 90


def test_leaving_range_resumes_chase_without_resetting_cooldown() -> None:
    """Keep the remaining cooldown across disengagement and renewed pursuit."""
    player = Player(pygame.Vector2(130, 100))
    enemy = Enemy(pygame.Vector2(100, 100))
    enemy.update_ai(player, 0.016, BOUNDS, ())
    player.position.x = 300
    player.update(pygame.Vector2(), 0.6, BOUNDS)
    enemy.update_ai(player, 0.6, BOUNDS, ())
    assert enemy.state == EnemyState.IDLE
    player.position.x = 150
    enemy.update_ai(player, 0.1, BOUNDS, ())
    assert enemy.state == EnemyState.CHASE
    player.position.x = 140
    enemy.update_ai(player, 0.1, BOUNDS, ())
    assert player.health == 90


def test_wall_blocks_attack() -> None:
    """Block melee damage when solid terrain separates the two centres."""
    enemy = Enemy(pygame.Vector2(100, 100), attack_range=96)
    player = Player(pygame.Vector2(180, 100))
    enemy.update_ai(player, 0.1, BOUNDS, (pygame.Rect(128, 96, 32, 32),))
    assert player.health == 100


def test_lethal_hit_ends_attacks() -> None:
    """Leave attack mode after the target reaches zero health."""
    enemy = Enemy(pygame.Vector2(100, 100))
    player = Player(pygame.Vector2(130, 100), max_health=5)
    enemy.update_ai(player, 0.016, BOUNDS, ())
    assert player.health == 0
    enemy.update_ai(player, 2, BOUNDS, ())
    assert enemy.state == EnemyState.IDLE
