"""Static 32-pixel dungeon artwork shared by every room."""

import pygame

from voidbound.core import settings


def floor_tile(variant: int) -> pygame.Surface:
    """Draw a stone floor with a deterministic surface detail.

    Args:
        variant: 1 and 2 select cracks, 3 rubble and 4 a rune. Other values use plain
            stone.

    Returns:
        A new 32 by 32 pixel floor surface.
    """
    tile = pygame.Surface((32, 32))
    tile.fill(settings.FLOOR_COLOR)
    tile.fill("#39334b", (2, 0, 27, 1))
    tile.fill("#201c30", (0, 30, 31, 1))
    tile.fill(settings.BACKGROUND_COLOR, (31, 0, 1, 32))
    tile.fill(settings.BACKGROUND_COLOR, (0, 31, 32, 1))
    if variant in (1, 2):
        crack = [(0, 7), (5, 9), (7, 13), (12, 14), (15, 19)]
        pygame.draw.lines(tile, "#191626", False, crack)
        pygame.draw.lines(tile, "#191626", False, [(7, 13), (4, 17), (4, 20)])
        tile.fill("#403851", (8, 15, 3, 1))
        if variant == 2:
            tile.blit(
                pygame.transform.rotate(tile.subsurface((0, 1, 31, 29)), 180), (0, 1)
            )
    elif variant == 3:
        for x, y, width in ((6, 20, 5), (13, 23, 3), (9, 16, 2)):
            tile.fill("#181525", (x, y + 1, width + 1, 2))
            tile.fill("#51465e", (x, y, width, 2))
            tile.fill("#74637b", (x, y, width - 1, 1))
    elif variant == 4:
        pygame.draw.lines(tile, "#443b55", True, [(16, 5), (27, 16), (16, 27), (5, 16)])
        pygame.draw.lines(
            tile, "#675678", True, [(16, 10), (20, 16), (16, 22), (12, 16)]
        )
        tile.fill("#a186ae", (15, 14, 2, 4))
    return tile


def wall_tile(torch: bool) -> pygame.Surface:
    """Draw masonry with an optional lit sconce.

    Args:
        torch: Include a flame and mounting bracket when true.

    Returns:
        A new 32 by 32 pixel wall surface.
    """
    tile = pygame.Surface((32, 32))
    tile.fill(settings.WALL_COLOR)
    tile.fill("#94849e", (1, 1, 30, 2))
    tile.fill("#473d59", (0, 10, 32, 3))
    tile.fill("#241d34", (0, 13, 32, 19))
    for x, y, width in ((0, 14, 20), (21, 14, 10), (0, 22, 9), (10, 22, 21)):
        tile.fill("#4b415d", (x, y, width, 7))
        tile.fill(settings.WALL_COLOR, (x, y, width, 3))
        tile.fill("#393149", (x, y + 6, width, 1))
    tile.fill("#332b42", (31, 0, 1, 13))
    if torch:
        tile.fill("#271928", (13, 13, 6, 14))
        tile.fill("#995038", (15, 16, 2, 9))
        tile.fill("#c18a52", (11, 15, 10, 2))
        pygame.draw.polygon(
            tile, "#ff773b", [(12, 14), (11, 9), (14, 11), (17, 3), (20, 10), (19, 14)]
        )
        pygame.draw.polygon(tile, "#ffe497", [(14, 14), (16, 8), (18, 14)])
    return tile


def pillar_tile() -> pygame.Surface:
    """Draw the carved pillar and its central crystal.

    Returns:
        A new 32 by 32 pixel pillar surface.
    """
    tile = pygame.Surface((32, 32))
    tile.fill("#251f34")
    tile.fill("#655671", (2, 3, 28, 27))
    tile.fill(settings.PILLAR_COLOR, (2, 1, 28, 25))
    tile.fill("#c0afc4", (4, 1, 24, 2))
    tile.fill("#51455f", (6, 5, 20, 18))
    tile.fill("#383047", (7, 6, 18, 16))
    pygame.draw.lines(tile, "#c8a0ff", True, [(16, 7), (22, 14), (16, 21), (10, 14)])
    tile.fill("#f0dfff", (15, 12, 2, 5))
    return tile
