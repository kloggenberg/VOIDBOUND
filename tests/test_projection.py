"""Check projection geometry independently of the painted bay."""

import pygame
import pytest

from voidbound.core.projection import DeckProjection
from voidbound.showcase.projection import PROJECTION


@pytest.mark.parametrize("near_drop", [60, 90, 135])
def test_rectangular_room_round_trip(near_drop: int) -> None:
    """Invert corners and fractional foot positions at different slopes."""
    deck = DeckProjection((800, 300), (420, 15), 400, 90, near_drop)
    assert deck.project(pygame.Vector2(800, 0)) == (820, 105)
    assert deck.project(pygame.Vector2(0, 300)) == (20, 105)
    assert deck.project(pygame.Vector2(800, 300)) == (420, 105 + near_drop)
    for point in [(0, 0), (800, 300), (120.25, 201.75), (800, 0), (0, 300)]:
        world = pygame.Vector2(point)
        assert deck.unproject(deck.project(world)) == world


def test_bay_interior_matches_painted_reference() -> None:
    """Preserve the original perspective between the four platform edges."""
    assert PROJECTION.project(pygame.Vector2(256, 256)) == (768, 468.5)
    assert PROJECTION.project(pygame.Vector2(384, 128)) == (1140, 460.625)


def test_equal_slopes_preserve_screen_speed() -> None:
    """Steer diagonally across a rectangular grid with parallel opposite edges."""
    deck = DeckProjection((800, 300), (420, 15), 400, 90, 90)
    start = pygame.Vector2(400, 150)
    keys = pygame.Vector2(-1, 1)
    velocity = deck.steering(keys, start, 0.1, 100)
    delta = deck.project(start + velocity * 0.1) - deck.project(start)
    assert delta == keys.normalize() * 10
    assert deck.steering(keys, start, 0, 100) == (0, 0)


def test_reject_collapsed_projection() -> None:
    """Require a positive span for each projected edge."""
    with pytest.raises(ValueError):
        DeckProjection((512, 512), (0, 0), 200, 0, 90)
