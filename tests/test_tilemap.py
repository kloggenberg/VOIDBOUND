import pygame
import pytest

from voidbound.core import settings
from voidbound.world.tilemap import Tile, TileMap


def test_map_has_wall_border_and_floor_interior() -> None:
    grid = TileMap(settings.MAP_COLUMNS, settings.MAP_ROWS, settings.TILE_SIZE)
    assert len(grid.tiles) == 11
    for y, row in enumerate(grid.tiles):
        assert len(row) == 20
        for x, tile in enumerate(row):
            expected = Tile.FLOOR if 0 < x < 19 and 0 < y < 10 else Tile.WALL
            assert tile is expected


@pytest.mark.parametrize("size", [1, 16, 32])
def test_render_uses_tile_size_and_row_column_order(size: int) -> None:
    grid = TileMap(5, 4, size)
    grid.tiles[1][2] = Tile.WALL
    surface = grid.render()
    assert surface.get_size() == (5 * size, 4 * size)
    assert surface.get_at((2 * size, size)) == pygame.Color(settings.WALL_COLOR)
    assert surface.get_at((size, 2 * size)) == pygame.Color(settings.FLOOR_COLOR)


@pytest.mark.parametrize("dimensions", [(0, 4, 32), (5, -1, 32), (5, 4, 0)])
def test_reject_invalid_dimensions(dimensions: tuple[int, int, int]) -> None:
    with pytest.raises(ValueError):
        TileMap(*dimensions)
