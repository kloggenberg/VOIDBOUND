"""Check the showcase projection independently of the original arena camera."""

import pygame
import pytest

from voidbound.core.timing import FIXED_DT
from voidbound.rendering.assets import AssetManager
from voidbound.rendering.character import CharacterSprite, facing_index
from voidbound.showcase.bay import ASSETS
from voidbound.showcase.projection import DECK, WALK_SPEED, project, steering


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


def test_scavenger_sheets_cover_all_poses(monkeypatch: pytest.MonkeyPatch) -> None:
    """Load the shipped artwork and verify coverage and original sprite sizes."""
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    pygame.display.init()
    try:
        pygame.display.set_mode((1, 1))
        assets = AssetManager(ASSETS)
        character = CharacterSprite.scavenger(assets)
        other = CharacterSprite.scavenger(assets)
        assert other.walk_frames is character.walk_frames
        assert other.sprint_frames is character.sprint_frames
        assert other.gait is not character.gait
        poses = {(angle, pose) for angle in range(8) for pose in range(4)}
        for frames, height in (
            (character.walk_frames, 116),
            (character.sprint_frames, 110),
        ):
            assert set(frames) == poses
            assert all(frame.get_height() == height for frame in frames.values())
    finally:
        pygame.display.quit()
