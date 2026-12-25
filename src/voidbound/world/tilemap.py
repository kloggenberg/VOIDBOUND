"""Store logical terrain and derive world-space collision rectangles."""

from enum import Enum, auto

import pygame


class Tile(Enum):
    """Identify walkable floor and the two solid materials, wall and pillar."""

    FLOOR = auto()
    WALL = auto()
    PILLAR = auto()


class TileMap:
    """Represent a rectangular grid in room-local coordinates.

    Attributes:
        tiles: Mutable rows accessed as tiles[y][x].
        tile_size: Side length of each cell in world pixels.
        bounds: Pixel rectangle spanning the grid from the origin.
    """

    def __init__(self, columns: int, rows: int, tile_size: int) -> None:
        """Create a grid initially filled with floor tiles.

        Args:
            columns: Width in tiles.
            rows: Height in tiles.
            tile_size: Positive side length of each tile in pixels.

        Raises:
            ValueError: Any dimension or the tile size is nonpositive.
        """
        if min(columns, rows, tile_size) <= 0:
            raise ValueError("Map dimensions and tile size must be positive")
        self.tile_size = tile_size
        self.bounds = pygame.Rect(0, 0, columns * tile_size, rows * tile_size)
        self.tiles = [[Tile.FLOOR] * columns for _ in range(rows)]

    def wall_rects(self, origin: tuple[int, int]) -> tuple[pygame.Rect, ...]:
        """Collect wall and pillar hitboxes in row-major order.

        Args:
            origin: World pixel coordinates of the top-left grid corner.

        Returns:
            One full-tile rectangle for each solid cell, offset by the origin.
        """
        left, top = origin
        size = self.tile_size
        return tuple(
            pygame.Rect(left + x * size, top + y * size, size, size)
            for y, row in enumerate(self.tiles)
            for x, tile in enumerate(row)
            if tile in (Tile.WALL, Tile.PILLAR)
        )
