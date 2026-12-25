"""Check rectangular room geometry and spawn selection."""

import pytest

from voidbound.world.room import Room
from voidbound.world.tilemap import Tile


@pytest.mark.parametrize("columns,rows", [(3, 3), (20, 11), (7, 12)])
def test_room_has_wall_border_and_floor_interior(columns: int, rows: int) -> None:
    """Require a solid perimeter around every interior floor tile."""
    tiles = Room(columns, rows, 32).tilemap.tiles
    assert len(tiles) == rows
    for y, row in enumerate(tiles):
        assert len(row) == columns
        for x, tile in enumerate(row):
            interior = 0 < x < columns - 1 and 0 < y < rows - 1
            assert tile is (Tile.FLOOR if interior else Tile.WALL)


@pytest.mark.parametrize(
    "columns,rows,size,expected",
    [(3, 3, 32, (48, 48)), (20, 11, 32, (336, 176)), (7, 6, 16, (56, 56))],
)
def test_spawn_on_central_floor_tile(
    columns: int, rows: int, size: int, expected: tuple[int, int]
) -> None:
    """Check pixel centres for odd, even and minimum-size rooms."""
    room = Room(columns, rows, size)
    assert room.player_spawn == expected
    x, y = room.player_spawn
    assert room.tilemap.tiles[y // size][x // size] is Tile.FLOOR


@pytest.mark.parametrize("columns,rows", [(2, 5), (6, 2), (0, 0)])
def test_room_requires_interior_space(columns: int, rows: int) -> None:
    """Reject dimensions that would leave no playable floor."""
    with pytest.raises(ValueError):
        Room(columns, rows, 32)
