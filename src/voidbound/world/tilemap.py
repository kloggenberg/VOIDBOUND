from enum import Enum, auto

import pygame

from voidbound.core import settings


class Tile(Enum):
    FLOOR = auto()
    WALL = auto()


class TileMap:
    """Store tiles by row and column, with a wall around the outer edge."""

    def __init__(self, columns: int, rows: int, tile_size: int) -> None:
        if min(columns, rows, tile_size) <= 0:
            raise ValueError("Map dimensions and tile size must be positive")
        self.tile_size = tile_size
        self.tiles = [
            [
                Tile.WALL if x in (0, columns - 1) or y in (0, rows - 1) else Tile.FLOOR
                for x in range(columns)
            ]
            for y in range(rows)
        ]

    def render(self) -> pygame.Surface:
        """Render a snapshot for reuse until the tiles change."""
        size = self.tile_size
        surface = pygame.Surface((len(self.tiles[0]) * size, len(self.tiles) * size))
        surface.fill(settings.BACKGROUND_COLOR)
        colors = {Tile.FLOOR: settings.FLOOR_COLOR, Tile.WALL: settings.WALL_COLOR}
        for y, row in enumerate(self.tiles):
            for x, tile in enumerate(row):
                rect = pygame.Rect(x * size, y * size, size, size)
                if size > 1:
                    rect.width -= 1
                    rect.height -= 1
                pygame.draw.rect(surface, colors[tile], rect)
        return surface
