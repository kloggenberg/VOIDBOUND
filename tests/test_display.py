"""Check the window lifecycle using the headless video driver."""

from collections.abc import Iterator

import pygame
import pytest

from voidbound.core.display import Display


@pytest.fixture
def display(monkeypatch: pytest.MonkeyPatch) -> Iterator[Display]:
    """Yield a temporary display and release Pygame after each case.

    Args:
        monkeypatch: Fixture that isolates the SDL driver selection.
    """
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    pygame.display.init()
    try:
        yield Display()
    finally:
        pygame.quit()


@pytest.mark.parametrize(
    "size,scale,offset",
    [
        ((640, 360), 1, (0, 0)),
        ((1280, 720), 2, (0, 0)),
        ((1600, 900), 2, (160, 90)),
        ((1920, 1080), 3, (0, 0)),
    ],
)
def test_pixel_scaling(
    display: Display, size: tuple[int, int], scale: int, offset: tuple[int, int]
) -> None:
    """Check pixel boundaries and black margins at several window sizes."""
    display.window = pygame.display.set_mode(size, pygame.RESIZABLE)
    display.canvas.fill("white")
    display.canvas.set_at((0, 0), "red")
    display.present()
    x, y = offset
    assert display.window.get_at((x + scale - 1, y + scale - 1)) == pygame.Color("red")
    assert display.window.get_at((x + scale, y)) == pygame.Color("white")
    if x:
        assert display.window.get_at((x - 1, y)) == pygame.Color("black")
        assert display.window.get_at((x, y - 1)) == pygame.Color("black")


def test_toggle_restores_resized_window(display: Display) -> None:
    """Restore the pre-fullscreen dimensions after the second toggle."""
    display.window = pygame.display.set_mode((900, 600), pygame.RESIZABLE)
    toggle = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F11)
    display.handle_event(toggle)
    assert display.window.get_flags() & pygame.FULLSCREEN
    display.present()
    display.handle_event(toggle)
    assert not display.window.get_flags() & pygame.FULLSCREEN
    assert display.window.get_size() == (900, 600)
    assert display.canvas.get_size() == (640, 360)


def test_minimum_window_size(display: Display) -> None:
    """Enforce the canvas width without changing an already valid height."""
    display.window = pygame.display.set_mode((500, 400), pygame.RESIZABLE)
    display.handle_event(pygame.event.Event(pygame.WINDOWRESIZED))
    assert display.window.get_size() == (640, 400)


@pytest.mark.parametrize(
    "size,expected",
    [
        ((1920, 1080), (0, 0, 1920, 1080)),
        ((1920, 1200), (0, 60, 1920, 1080)),
        ((2560, 1080), (320, 0, 1920, 1080)),
    ],
)
def test_showcase_fits_screen(
    display: Display, size: tuple[int, int], expected: tuple[int, int, int, int]
) -> None:
    """Fill a 16:9 screen and centre the complete frame on other displays."""
    display.canvas = pygame.Surface((1280, 720))
    display.integer_scale = False
    display.window = pygame.display.set_mode(size, pygame.RESIZABLE)
    display.canvas.fill("white")
    display.present()
    area = pygame.Rect(expected)
    assert display.window_to_canvas(area.center) == (640, 360)
    assert display.window_to_canvas(area.topleft) == (0, 0)
    assert display.window_to_canvas((area.left - 1, area.centery)) is None
    assert display.window_to_canvas((area.centerx, area.top - 1)) is None
    assert display.window_to_canvas(area.bottomright) is None
    for point in (area.topleft, (area.right - 1, area.bottom - 1)):
        assert display.window.get_at(point) == pygame.Color("white")
    if area.left:
        assert display.window.get_at((area.left - 1, area.centery)) == pygame.Color(
            "black"
        )
    if area.top:
        assert display.window.get_at((area.centerx, area.top - 1)) == pygame.Color(
            "black"
        )
