"""Check projection and camera limits in world space."""

import pygame
import pytest

from voidbound.core.camera import Camera


def test_camera_tracks_fractional_position_without_moving_player() -> None:
    """Round the viewport centre without losing subpixel simulation precision."""
    camera = Camera((640, 360), pygame.Rect(0, 0, 1280, 768))
    position = pygame.Vector2(656.75, 400.25)
    camera.follow(position)
    assert camera.viewport.center == (657, 400)
    assert camera.world_to_screen(position) == (320, 180)
    assert position == (656.75, 400.25)


@pytest.mark.parametrize(
    "target,origin",
    [
        ((44, 44), (0, 0)),
        ((1236, 44), (640, 0)),
        ((44, 724), (0, 408)),
        ((1236, 724), (640, 408)),
        ((44, 400), (0, 220)),
    ],
)
def test_camera_stays_inside_room(
    target: tuple[int, int], origin: tuple[int, int]
) -> None:
    """Keep corners and edges in view as the player reaches the perimeter."""
    bounds = pygame.Rect(0, 0, 1280, 768)
    camera = Camera((640, 360), bounds)
    player = pygame.Vector2(target)
    camera.follow(player)
    assert bounds.contains(camera.viewport)
    assert camera.viewport.topleft == origin
    assert camera.world_to_screen(player) == (
        target[0] - origin[0],
        target[1] - origin[1],
    )
