import pygame
import pytest

from voidbound.core import settings
from voidbound.world.tilemap import Tile, TileMap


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
