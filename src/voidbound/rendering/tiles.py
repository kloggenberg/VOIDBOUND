"""Translate logical tile grids into cached terrain and light positions."""

from dataclasses import dataclass

import pygame

from voidbound.rendering.decoration import floor_tile, pillar_tile, wall_tile
from voidbound.world.tilemap import Tile, TileMap


@dataclass
class Terrain:
    """Pair static artwork with the flames drawn into it.

    Attributes:
        surface: Full room image in world pixels.
        torches: World-space flame centres for dynamic lighting.
    """

    surface: pygame.Surface
    torches: list[tuple[int, int]]


def render_terrain(grid: TileMap) -> Terrain:
    """Bake artwork and flame locations together in row-major order.

    Args:
        grid: Completed layout with dimensions and tile types.

    Returns:
        A terrain snapshot independent of subsequent grid edits.
    """
    size = grid.tile_size
    surface = pygame.Surface(grid.bounds.size)
    torches: list[tuple[int, int]] = []

    def scaled(tile: pygame.Surface) -> pygame.Surface:
        """Resize native artwork to the configured square tile size.

        Args:
            tile: Source artwork.

        Returns:
            A scaled copy using nearest-neighbour sampling.
        """
        return pygame.transform.scale(tile, (size, size))

    floors = [scaled(floor_tile(i)) for i in range(5)]
    walls = [scaled(wall_tile(False)), scaled(wall_tile(True))]
    pillar = scaled(pillar_tile())
    for y, row in enumerate(grid.tiles):
        for x, tile in enumerate(row):
            if tile is Tile.FLOOR:
                # Stable variation without changing the dungeon or its random seed.
                variant = (x * 17 + y * 31 + x * y * 7 + x * x + y * y) % 19
                image = floors[variant] if variant < len(floors) else floors[0]
            elif tile is Tile.WALL:
                torch = (x + 3 * y) % 7 == 3
                image = walls[1] if torch else walls[0]
                if torch:
                    # Flames sit ten pixels down on the original 32px artwork.
                    torches.append((x * size + size // 2, y * size + 10 * size // 32))
            else:
                image = pillar
            surface.blit(image, (x * size, y * size))
    return Terrain(surface, torches)
