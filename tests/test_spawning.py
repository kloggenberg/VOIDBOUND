"""Check valid and obstructed enemy placements in the arena."""

import pygame
import pytest

from voidbound.entities.player import Player
from voidbound.world.dungeon import build_dungeon
from voidbound.world.spawning import spawn_enemies
from voidbound.world.tilemap import Tile


def test_spawn_five_enemies_clear_of_obstacles_and_player() -> None:
    """Require distinct hitboxes clear of solid tiles and the player."""
    room = build_dungeon(40, 24, 32)
    player = Player(pygame.Vector2(room.player_spawn))
    occupied = list(room.tilemap.wall_rects((0, 0)))
    marker = pygame.Rect(0, 0, player.size, player.size)
    marker.center = room.player_spawn
    occupied.append(marker)
    enemies = spawn_enemies(room)
    assert len(enemies) == 5
    for enemy in enemies:
        rect = pygame.Rect(0, 0, enemy.size, enemy.size)
        rect.center = enemy.position
        assert rect.collidelist(occupied) == -1
        occupied.append(rect)


@pytest.mark.parametrize("obstacle", [Tile.PILLAR, Tile.WALL])
def test_blocked_enemy_spawn_is_rejected(obstacle: Tile) -> None:
    """Reject a predefined position occupied by a wall or pillar."""
    room = build_dungeon(40, 24, 32)
    room.tilemap.tiles[6][6] = obstacle
    with pytest.raises(ValueError, match="floor tile"):
        spawn_enemies(room)
