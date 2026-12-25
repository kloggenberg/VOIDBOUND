"""Check tile dimensions, artwork coordinates and collision stability."""

import pygame
import pytest

from voidbound.core import settings
from voidbound.rendering.tiles import render_terrain
from voidbound.world.tilemap import Tile, TileMap


@pytest.mark.parametrize("size", [1, 16, 32])
def test_render_uses_tile_size_and_row_column_order(size: int) -> None:
    """Distinguish an asymmetric wall placement from its transpose."""
    grid = TileMap(5, 4, size)
    grid.tiles[1][2] = Tile.WALL
    surface = render_terrain(grid).surface
    assert surface.get_size() == (5 * size, 4 * size)
    assert surface.get_at((2 * size, size)) == pygame.Color(settings.WALL_COLOR)
    assert surface.get_at((size, 2 * size)) == pygame.Color(settings.FLOOR_COLOR)


@pytest.mark.parametrize("dimensions", [(0, 4, 32), (5, -1, 32), (5, 4, 0)])
def test_reject_invalid_dimensions(dimensions: tuple[int, int, int]) -> None:
    """Reject zero or negative map dimensions and tile sizes."""
    with pytest.raises(ValueError):
        TileMap(*dimensions)


def test_decoration_is_repeatable_and_preserves_collision() -> None:
    """Compare repeated terrain snapshots and check that solids stay fixed."""
    grid = TileMap(8, 8, 32)
    grid.tiles[0][3] = Tile.WALL
    grid.tiles[1][1] = Tile.PILLAR
    walls = grid.wall_rects((0, 0))
    first = render_terrain(grid).surface
    second = render_terrain(grid).surface
    assert pygame.image.tobytes(first, "RGB") == pygame.image.tobytes(second, "RGB")
    assert grid.wall_rects((0, 0)) == walls
    assert first.get_at((3 * 32 + 16, 12)) == pygame.Color("#ffe497")
    assert first.get_at((32 + 15, 32 + 14)) == pygame.Color("#f0dfff")
