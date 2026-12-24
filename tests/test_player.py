import pygame
import pytest

from voidbound.entities.player import Player


@pytest.mark.parametrize("fps", [30, 60, 144])
@pytest.mark.parametrize("direction", [(0, 0), (1, 0), (-1, 1)])
def test_distance_after_one_second(fps: int, direction: tuple[int, int]) -> None:
    bounds = pygame.Rect(0, 0, 960, 540)
    player = Player(pygame.Vector2(bounds.center))
    for _ in range(fps):
        player.move(pygame.Vector2(direction), 1 / fps, bounds)

    expected = player.speed if any(direction) else 0
    assert player.position.distance_to(bounds.center) == pytest.approx(expected)


def test_player_stays_visible() -> None:
    bounds = pygame.Rect(0, 0, 100, 100)
    player = Player(pygame.Vector2(bounds.center))
    player.move(pygame.Vector2(-1, -1), 1, bounds)
    assert player.position == (12, 12)
    player.move(pygame.Vector2(1, 1), 1, bounds)
    assert player.position == (88, 88)
