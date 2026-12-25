from enum import Enum, auto

import pygame


class Tile(Enum):
    FLOOR = auto()
    WALL = auto()
    PILLAR = auto()


class TileMap:
    """Store tiles by row and column."""

    def __init__(self, columns: int, rows: int, tile_size: int) -> None:
        if min(columns, rows, tile_size) <= 0:
            raise ValueError("Map dimensions and tile size must be positive")
        self.tile_size = tile_size
        self.bounds = pygame.Rect(0, 0, columns * tile_size, rows * tile_size)
        self.tiles = [[Tile.FLOOR] * columns for _ in range(rows)]

    def wall_rects(self, origin: tuple[int, int]) -> tuple[pygame.Rect, ...]:
        """Return solid tile bounds aligned with the rendered map."""
        left, top = origin
        size = self.tile_size
        return tuple(
            pygame.Rect(left + x * size, top + y * size, size, size)
            for y, row in enumerate(self.tiles)
            for x, tile in enumerate(row)
            if tile in (Tile.WALL, Tile.PILLAR)
        )
