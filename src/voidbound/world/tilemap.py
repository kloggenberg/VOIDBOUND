from enum import Enum, auto

import pygame

from voidbound.core import settings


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

    def render(self) -> pygame.Surface:
        """Render a snapshot for reuse until the tiles change."""
        size = self.tile_size
        surface = pygame.Surface((len(self.tiles[0]) * size, len(self.tiles) * size))
        surface.fill(settings.BACKGROUND_COLOR)
        colors = {
            Tile.FLOOR: settings.FLOOR_COLOR,
            Tile.WALL: settings.WALL_COLOR,
            Tile.PILLAR: settings.PILLAR_COLOR,
        }
        for y, row in enumerate(self.tiles):
            for x, tile in enumerate(row):
                rect = pygame.Rect(x * size, y * size, size, size)
                if size > 1:
                    rect.width -= 1
                    rect.height -= 1
                pygame.draw.rect(surface, colors[tile], rect)
        return surface
