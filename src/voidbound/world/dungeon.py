"""Assemble the fixed arena from mirrored architectural features."""

from voidbound.world.room import Room
from voidbound.world.tilemap import Tile


def build_dungeon(columns: int, rows: int, tile_size: int) -> Room:
    """Build the arena by reflecting its northwest quarter across both axes.

    Args:
        columns: Width in tiles.
        rows: Height in tiles.
        tile_size: Positive side length of each tile in pixels.

    Returns:
        A room containing perimeter walls, pillars and internal partitions.

    Raises:
        ValueError: The grid is smaller than 40 by 24 or tile size is invalid.
    """
    if columns < 40 or rows < 24:
        raise ValueError("This layout needs at least 40 columns and 24 rows")
    room = Room(columns, rows, tile_size)
    tiles = room.tilemap.tiles
    mid_x, mid_y = columns // 2, rows // 2

    def place(x: int, y: int, tile: Tile) -> None:
        """Set a tile and its three reflected counterparts.

        Args:
            x: Source column.
            y: Source row.
            tile: Material to place at all four positions.
        """
        for column in (x, columns - 1 - x):
            for row in (y, rows - 1 - y):
                tiles[row][column] = tile

    # Stone pillars in the outer galleries and around the central arena.
    for left, top in ((4, 4), (mid_x - 7, mid_y - 4)):
        for x in range(left, left + 2):
            for y in range(top, top + 2):
                place(x, y, Tile.PILLAR)

    # Short dividing walls, with gaps between the perimeter and the arena.
    for y in range(1, 5):
        place(mid_x - 1, y, Tile.WALL)
    for x in range(1, 5):
        place(x, mid_y - 1, Tile.WALL)
    for x in range(8, 12):
        place(x, mid_y - 4, Tile.WALL)
    for y in range(mid_y - 6, mid_y - 4):
        place(8, y, Tile.WALL)

    return room
