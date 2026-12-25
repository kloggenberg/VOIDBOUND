from enum import Enum, auto

import pygame

from voidbound.world.decoration import floor_tile, pillar_tile, wall_tile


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

    def has_torch(self, x: int, y: int) -> bool:
        return self.tiles[y][x] is Tile.WALL and (x + 3 * y) % 7 == 3

    def torch_centers(self) -> list[tuple[int, int]]:
        """Locate the flames, ten pixels down on the original 32px artwork."""
        size = self.tile_size
        return [
            (x * size + size // 2, y * size + 10 * size // 32)
            for y, row in enumerate(self.tiles)
            for x in range(len(row))
            if self.has_torch(x, y)
        ]

    def render(self) -> pygame.Surface:
        """Render a snapshot for reuse until the tiles change."""
        size = self.tile_size
        surface = pygame.Surface((len(self.tiles[0]) * size, len(self.tiles) * size))

        def scaled(tile: pygame.Surface) -> pygame.Surface:
            return pygame.transform.scale(tile, (size, size))

        floors = [scaled(floor_tile(i)) for i in range(5)]
        walls = [scaled(wall_tile(False)), scaled(wall_tile(True))]
        pillar = scaled(pillar_tile())
        for y, row in enumerate(self.tiles):
            for x, tile in enumerate(row):
                if tile is Tile.FLOOR:
                    # Stable variation without changing the dungeon or its random seed.
                    variant = (x * 17 + y * 31 + x * y * 7 + x * x + y * y) % 19
                    image = floors[variant] if variant < len(floors) else floors[0]
                elif tile is Tile.WALL:
                    image = walls[1] if self.has_torch(x, y) else walls[0]
                else:
                    image = pillar
                surface.blit(image, (x * size, y * size))
        return surface
