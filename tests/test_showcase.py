"""Check the showcase projection independently of the original arena camera."""

import pygame
import pytest

from voidbound.core.timing import FIXED_DT
from voidbound.showcase.projection import DECK, WALK_SPEED, project, steering
from voidbound.showcase.view import Gait, facing_index


@pytest.mark.parametrize("sprinting, speed", [(False, WALK_SPEED), (True, 352.0)])
@pytest.mark.parametrize("origin", [(256, 256), (64, 400), (432, 72)])
@pytest.mark.parametrize(
    "angle,direction",
    list(
        enumerate(
            [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
        )
    ),
)
def test_controls_follow_screen_axes(
    origin: tuple[int, int],
    angle: int,
    direction: tuple[int, int],
    sprinting: bool,
    speed: float,
) -> None:
    """Check projected speed and facing for cardinal and diagonal steps."""
    position = pygame.Vector2(origin)
    keys = pygame.Vector2(direction)
    step = steering(keys, position, FIXED_DT, sprinting=sprinting) * FIXED_DT
    projected = project(position + step) - project(position)
    assert projected.length() == pytest.approx(speed * FIXED_DT)
    assert projected.normalize().dot(keys.normalize()) == pytest.approx(1)
    assert facing_index(projected) == angle


@pytest.mark.parametrize("sprinting", [False, True])
def test_no_input_stops_motion(sprinting: bool) -> None:
    """Holding Shift alone must produce zero velocity."""
    position = pygame.Vector2(DECK.center)
    assert steering(pygame.Vector2(), position, FIXED_DT, sprinting=sprinting) == (0, 0)


def test_deck_corners_match_artwork() -> None:
    """Anchor the deck edges to the painted platform at native render size."""
    assert project(pygame.Vector2(DECK.topleft)) == (768, 167)
    assert project(pygame.Vector2(DECK.topright)) == (1512, 437)
    assert project(pygame.Vector2(DECK.bottomleft)) == (24, 437)
    assert project(pygame.Vector2(DECK.bottomright)) == (768, 833)


def test_walk_sprint_and_idle_share_facing() -> None:
    """Keep the stride phase across pace changes and stop at a blocked edge."""
    gait = Gait()
    gait.advance(pygame.Vector2(-24, 0), False)
    assert gait.phase == 1
    assert not gait.sprinting
    gait.advance(pygame.Vector2(-30, 0), True)
    assert gait.sprinting
    assert gait.phase == 2
    gait.advance(pygame.Vector2(-24, 0), False)
    assert not gait.sprinting
    assert gait.phase == 3
    gait.advance(pygame.Vector2(), True)
    assert not gait.sprinting
    assert gait.facing == 4
    assert gait.phase == 0


def test_sprint_cycle_wraps_at_one_full_stride() -> None:
    """A full diagonal stride uses the same distance as a horizontal one."""
    gait = Gait()
    gait.advance(pygame.Vector2(72, 96), True)
    assert gait.phase == 0
    assert gait.sprinting
    assert gait.facing == 1
