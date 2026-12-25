"""Check hitbox resolution across walls, corners and long frames."""

import pygame
import pytest

from voidbound.entities.player import Player, PlayerState
from voidbound.world.room import Room
from voidbound.world.tilemap import Tile

BOUNDS = pygame.Rect(0, 0, 640, 360)
WALLS = Room(20, 11, 32).tilemap.wall_rects((0, 4))


@pytest.mark.parametrize(
    "direction,expected",
    [
        ((-1, 0), (44, 180)),
        ((1, 0), (596, 180)),
        ((0, -1), (320, 48)),
        ((0, 1), (320, 312)),
        ((1, 1), (596, 312)),
        ((-1, -1), (44, 48)),
    ],
)
def test_wall_stops_player(
    direction: tuple[int, int], expected: tuple[int, int]
) -> None:
    """Stop repeated input against the boundary without reporting movement."""
    player = Player(pygame.Vector2(BOUNDS.center))
    player.update(pygame.Vector2(direction), 2, BOUNDS, WALLS)
    assert player.position == expected
    player.update(pygame.Vector2(direction), 1 / 60, BOUNDS, WALLS)
    assert player.position == expected
    assert player.state == PlayerState.IDLE


def test_slide_along_wall_then_move_away() -> None:
    """Retain tangential movement and allow immediate departure from a wall."""
    player = Player(pygame.Vector2(44, 180))
    player.update(pygame.Vector2(-1, 1), 0.1, BOUNDS, WALLS)
    assert player.position.x == 44
    assert player.position.y == pytest.approx(180 + 24 / 2**0.5)
    assert player.state == PlayerState.MOVING
    player.update(pygame.Vector2(1, 0), 0.1, BOUNDS, WALLS)
    assert player.position.x == 68


def test_large_step_cannot_skip_internal_wall() -> None:
    """Prevent a large displacement from crossing an interior obstacle."""
    room = Room(20, 11, 32)
    room.tilemap.tiles[5][5] = Tile.WALL
    player = Player(pygame.Vector2(80, 180))
    player.update(pygame.Vector2(1, 0), 1, BOUNDS, room.tilemap.wall_rects((0, 4)))
    assert player.position == (148, 180)
