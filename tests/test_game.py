from unittest.mock import patch

import pygame
import pytest

from voidbound.core import game, settings


@pytest.mark.parametrize(
    "exit_event",
    [
        pygame.event.Event(pygame.QUIT),
        pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE),
    ],
)
def test_window_draws_player_and_closes(
    monkeypatch: pytest.MonkeyPatch, exit_event: pygame.event.Event
) -> None:
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    frames = []

    def capture_frame() -> None:
        frames.append(pygame.display.get_surface().copy())

    with (
        patch("pygame.time.Clock") as clock,
        patch("pygame.event.get", side_effect=[[], [exit_event]]),
        patch("pygame.display.flip", side_effect=capture_frame),
    ):
        clock.return_value.tick.return_value = 16
        game.run()

    assert not pygame.display.get_init()
    (frame,) = frames
    assert frame.get_size() == settings.WINDOW_SIZE
    assert frame.get_at(frame.get_rect().center) == pygame.Color(settings.PLAYER_COLOR)
    assert frame.get_at((0, 0)) == pygame.Color(settings.FLOOR_COLOR)
    assert frame.get_at((30, 0)) == pygame.Color(settings.BACKGROUND_COLOR)
    assert frame.get_at((896, 232)) == pygame.Color(settings.ENEMY_COLOR)
