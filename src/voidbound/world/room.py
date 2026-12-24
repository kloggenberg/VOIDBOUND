from voidbound.world.tilemap import Tile, TileMap


class Room:
    """A rectangular room with a one-tile wall around its floor."""

    def __init__(self, columns: int, rows: int, tile_size: int) -> None:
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
