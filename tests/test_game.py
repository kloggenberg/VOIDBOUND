"""Exercise the main loop with a headless display and controlled frame times."""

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
    """Capture one rendered frame before handling either supported exit event."""
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    frames = []

    def capture_frame() -> None:
        """Copy the canvas presented to the window before shutdown."""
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
    assert frame.get_at((0, 0)).b < pygame.Color(settings.FLOOR_COLOR).b
    assert frame.get_at((30, 0)).b < frame.get_at((0, 0)).b
    assert frame.get_at((896, 232)) == pygame.Color(settings.ENEMY_COLOR)


def test_game_updates_simulation_independently_of_rendering(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Count simulation ticks and presentations separately across uneven frames."""
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    quit_event = pygame.event.Event(pygame.QUIT)
    with (
        patch("pygame.time.Clock") as clock,
        patch("pygame.event.get", side_effect=[[], [], [quit_event]]),
        patch("pygame.display.flip") as present,
        patch("voidbound.entities.player.Player.update") as player_update,
        patch("voidbound.entities.enemy.Enemy.update_ai") as enemy_update,
    ):
        clock.return_value.tick.side_effect = [10, 40, 0]
        game.run()

    assert present.call_count == 2
    assert player_update.call_count == 3
    assert enemy_update.call_count == 3 * 5
    for update in (player_update, enemy_update):
        assert all(call.args[1] == 1 / 60 for call in update.call_args_list)
