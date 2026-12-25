"""Check the handcrafted arena for accessibility and solid artwork."""

import pygame

from voidbound.core import settings
from voidbound.rendering.tiles import render_terrain
from voidbound.world.dungeon import build_dungeon
from voidbound.world.tilemap import Tile


def test_all_floor_tiles_reachable_from_spawn() -> None:
    """Flood-fill from spawn and require every floor cell to be reachable."""
    room = build_dungeon(settings.MAP_COLUMNS, settings.MAP_ROWS, settings.TILE_SIZE)
    size = room.tilemap.tile_size
    x, y = room.player_spawn
    spawn = x // size, y // size
    floors = {
        (column, row)
        for row, tiles in enumerate(room.tilemap.tiles)
        for column, tile in enumerate(tiles)
        if tile is Tile.FLOOR
    }
    assert spawn in floors
    pending = [spawn]
    while pending:
        x, y = pending.pop()
        if (x, y) in floors:
            floors.remove((x, y))
            pending.extend([(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)])
    assert not floors


def test_interior_obstacles_are_visible_and_solid() -> None:
    """Match rendered pillar and wall samples to their collision rectangles."""
    grid = build_dungeon(40, 24, 32).tilemap
    terrain = render_terrain(grid).surface
    walls = grid.wall_rects((0, 0))
    for x, y, color in [(13, 8, settings.PILLAR_COLOR), (8, 6, settings.WALL_COLOR)]:
        rect = pygame.Rect(x * 32, y * 32, 32, 32)
        assert rect in walls
        assert terrain.get_at((rect.left + 3, rect.top + 8)) == pygame.Color(color)
