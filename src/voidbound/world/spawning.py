"""Place enemies at fixed landmarks in the handcrafted arena."""

import pygame

from voidbound.entities.enemy import Enemy
from voidbound.world.room import Room
from voidbound.world.tilemap import Tile


def spawn_enemies(room: Room) -> list[Enemy]:
    """Place one enemy near the arena centre and four in the outer galleries.

    Args:
        room: Completed arena with solid tiles and a player spawn.

    Returns:
        New enemies positioned at floor tile centres in world pixels.

    Raises:
        ValueError: A location is outside the floor, coincides with the player spawn
            or cannot fit the enemy hitbox.
    """
    tiles = room.tilemap.tiles
    size = room.tilemap.tile_size
    columns, rows = len(tiles[0]), len(tiles)
    locations = [
        (columns // 2 + 4, rows // 2 - 2),
        (6, 6),
        (columns - 7, 6),
        (6, rows - 7),
        (columns - 7, rows - 7),
    ]
    enemies = []
    for x, y in locations:
        if not (0 <= x < columns and 0 <= y < rows) or tiles[y][x] != Tile.FLOOR:
            raise ValueError(f"Enemy spawn {(x, y)} must be on a floor tile")
        center = (x * size + size // 2, y * size + size // 2)
        enemy = Enemy(pygame.Vector2(center))
        if enemy.size > size or center == room.player_spawn:
            raise ValueError(f"Enemy cannot safely spawn at {(x, y)}")
        enemies.append(enemy)
    return enemies
