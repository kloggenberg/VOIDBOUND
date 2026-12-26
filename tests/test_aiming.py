"""Check Sector 03 pointer targeting and independent movement."""

import pygame
import pytest

from voidbound.entities.player import Player
from voidbound.showcase.projection import DECK, aim_target, project
from voidbound.showcase.view import draw_reticle


@pytest.mark.parametrize("origin", [(0, 0), (128, 53), (256, 144)])
def test_pointer_tracks_camera(origin: tuple[int, int]) -> None:
    """Recover a target that projects back under the cursor as the camera moves."""
    viewport = pygame.Rect(origin, (1280, 720))
    pointer = pygame.Vector2(357.25, 492.5)
    target = aim_target(pointer, viewport)
    assert project(target) - pygame.Vector2(origin) == pointer


def test_aim_survives_movement_and_zero_distance() -> None:
    """Keep a valid heading while strafing or pointing at the player's feet."""
    player = Player(pygame.Vector2(DECK.center))
    player.aim_at(player.position + pygame.Vector2(30, 40))
    player.update(pygame.Vector2(-1, 0), 1 / 60, DECK)
    assert player.facing == (-1, 0)
    assert player.aim_dir == (0.6, 0.8)
    player.aim_at(player.position)
    assert player.aim_dir == (0.6, 0.8)


def test_reticle_leaves_target_visible() -> None:
    """Keep the centre open and clip cleanly at the canvas boundary."""
    canvas = pygame.Surface((40, 40))
    canvas.fill("white")
    draw_reticle(canvas, pygame.Vector2(20, 20))
    assert canvas.get_at((20, 20)) == pygame.Color("white")
    for point in ((12, 20), (28, 20), (20, 12), (20, 28)):
        assert canvas.get_at(point) == pygame.Color("#39e5ef")
    draw_reticle(canvas, pygame.Vector2())
    assert canvas.get_at((0, 8)) == pygame.Color("#39e5ef")
