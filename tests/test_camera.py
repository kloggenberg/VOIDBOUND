"""Check instant and smooth tracking in room and artwork coordinates."""

from math import log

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


def test_bay_camera_clamps_before_smoothing() -> None:
    """Move halfway to the clamped corner after one response half-life."""
    bounds = pygame.Rect(0, 0, 1536, 864)
    camera = Camera((1280, 720), bounds, origin=(128, 52))
    feet = pygame.Vector2(1512, 833)
    camera.follow_smoothly(feet, 0, rate=7, look_up=55)
    assert camera.viewport.topleft == (128, 52)
    camera.follow_smoothly(feet, log(2) / 7, rate=7, look_up=55)
    assert camera.viewport.topleft == (192, 98)
    camera.follow_smoothly(feet, 10, rate=7, look_up=55)
    assert camera.viewport.bottomright == bounds.bottomright


def test_bay_camera_keeps_framing_across_frame_rates() -> None:
    """Keep subpixel travel and the original vertical framing at spawn."""
    feet = pygame.Vector2(768, 468.5)
    for frames in (1, 60, 144):
        camera = Camera((1280, 720), pygame.Rect(0, 0, 1536, 864), origin=(128, 52))
        for _ in range(frames):
            camera.follow_smoothly(feet, 1 / frames, rate=7, look_up=55)
        assert camera.viewport.topleft == (128, 53)
        assert camera.world_to_screen(feet) == (640, 415)
    assert feet == (768, 468.5)


def test_smooth_tracking_resumes_from_instant_position() -> None:
    """Start easing from the last snap when switching tracking modes."""
    camera = Camera((100, 80), pygame.Rect(0, 0, 400, 320))
    camera.follow(pygame.Vector2(250, 140))
    camera.follow_smoothly(pygame.Vector2(50, 40), log(2), rate=1)
    assert camera.viewport.topleft == (100, 50)
