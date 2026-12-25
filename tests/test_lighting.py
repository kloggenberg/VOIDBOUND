"""Check light placement, camera projection and flicker."""

import pygame

from voidbound.rendering.lighting import Lighting
from voidbound.rendering.tiles import render_terrain
from voidbound.world.tilemap import Tile, TileMap


def test_light_sources_match_decorated_walls() -> None:
    """Include flame positions only for walls painted with a torch."""
    grid = TileMap(8, 8, 32)
    grid.tiles[0][3] = Tile.WALL
    grid.tiles[0][4] = Tile.WALL
    grid.tiles[1][0] = Tile.PILLAR
    assert render_terrain(grid).torches == [(112, 10)]


def test_player_light_tracks_screen_position() -> None:
    """Keep peak illumination at the supplied canvas position."""
    canvas = pygame.Surface((640, 360))
    lighting = Lighting(canvas.get_size())
    for center in [(320, 180), (44, 44)]:
        canvas.fill("white")
        lighting.apply(canvas, canvas.get_rect(), center, [], 0)
        assert canvas.get_at(center) == pygame.Color("white")
        assert canvas.get_at((639, 359)).r < canvas.get_at(center).r


def test_torch_flickers_and_moves_with_viewport() -> None:
    """Vary brightness over time while anchoring the light to its world tile."""
    canvas = pygame.Surface((640, 360))
    lighting = Lighting(canvas.get_size())
    viewport = canvas.get_rect()
    intensities = set()
    for _ in range(20):
        canvas.fill((40, 40, 40))
        lighting.apply(canvas, viewport, (560, 180), [(200, 180)], 0.05)
        glow = canvas.get_at((200, 180))
        assert glow.r > glow.g > glow.b
        intensities.add(glow.r)
    assert len(intensities) > 1

    viewport.x = 120
    canvas.fill((40, 40, 40))
    lighting.apply(canvas, viewport, (560, 180), [(200, 180)], 0)
    assert canvas.get_at((80, 180)) == glow
    assert canvas.get_at((200, 180)).r < glow.r
