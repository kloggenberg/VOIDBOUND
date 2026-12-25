"""Define the rectangular room shell and its default spawn location."""

from voidbound.world.tilemap import Tile, TileMap


class Room:
    """Enclose a floor grid in a one-tile perimeter wall.

    Attributes:
        tilemap: Room layout indexed by row and then column.
        player_spawn: Centre of the chosen floor tile in room-local pixels.
    """

    def __init__(self, columns: int, rows: int, tile_size: int) -> None:
        """Build an empty room with space for at least one interior tile.

        Args:
            columns: Width in tiles.
            rows: Height in tiles.
            tile_size: Positive side length of each tile in pixels.

        Raises:
            ValueError: Either dimension is below three or tile size is invalid.
        """
        if columns < 3 or rows < 3:
            raise ValueError("A room needs at least 3 columns and 3 rows")

        self.tilemap = TileMap(columns, rows, tile_size)
        tiles = self.tilemap.tiles
        for row in tiles:
            row[0] = row[-1] = Tile.WALL
        for x in range(columns):
            tiles[0][x] = tiles[-1][x] = Tile.WALL

        # Room-local pixels, using the right/lower central tile for even dimensions.
        self.player_spawn = (
            (columns // 2) * tile_size + tile_size // 2,
            (rows // 2) * tile_size + tile_size // 2,
        )
