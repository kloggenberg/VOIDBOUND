"""Check dash targeting, fixed tick timing and damage protection."""

from unittest.mock import Mock

import pygame
import pytest

from voidbound.entities.player import Player
from voidbound.rendering.character import CharacterSprite
from voidbound.showcase.bay import dash_heading, step_player
from voidbound.showcase.projection import DECK, project
from voidbound.systems.dash import COOLDOWN_TICKS, DURATION, PROTECTED_TICKS


def test_dash_heading_prioritises_movement_then_cursor() -> None:
    """Use the displayed viewport and preserve aim when the pointer disappears."""
    player = Player(pygame.Vector2(DECK.center))
    viewport = pygame.Rect(128, 52, 1280, 720)
    cursor = project(player.position) - pygame.Vector2(viewport.topleft)
    left = pygame.Vector2(-1, 0)
    idle = pygame.Vector2()
    assert dash_heading(player, left, cursor + (45, 0), viewport) == left
    assert dash_heading(player, idle, cursor + (45, 0), viewport).normalize() == (1, 0)
    player.aim_dir = pygame.Vector2(1, -1).normalize()
    assert dash_heading(player, idle, None, viewport).normalize() == (1, 0)
    assert dash_heading(player, idle, cursor, viewport).normalize() == (1, 0)


def test_fallback_aim_reverses_exactly_off_centre() -> None:
    """Opposite aim directions must remain opposite on the sloped deck."""
    player = Player(pygame.Vector2(128, 384))
    viewport = pygame.Rect(0, 0, 1280, 720)
    player.aim_dir = pygame.Vector2(3, -4).normalize()
    forward = dash_heading(player, pygame.Vector2(), None, viewport)
    player.aim_dir = -player.aim_dir
    backward = dash_heading(player, pygame.Vector2(), None, viewport)
    assert forward.length_squared() > 0
    assert backward == -forward


@pytest.mark.parametrize("heading", [(1, 0), (0, -1), (-1, 1)])
def test_dash_locks_heading_and_distance(heading: tuple[int, int]) -> None:
    """Changing movement and sprint input cannot redirect an active dash."""
    player = Player(pygame.Vector2(DECK.center), size=36)
    sprite = Mock()
    start = project(player.position)
    direction = pygame.Vector2(heading)
    for tick in range(DURATION):
        step_player(player, sprite, -direction, True, direction if tick == 0 else None)
    assert project(player.position) - start == direction.normalize() * 150
    step_player(player, sprite, pygame.Vector2(), False, None)
    assert not player.dash.active


def test_dash_damage_window_and_cooldown() -> None:
    """Ignore early damage and discard repeated requests until ready."""
    player = Player(pygame.Vector2(DECK.center))
    right = pygame.Vector2(1, 0)
    player.dash.advance(right)
    for tick in range(COOLDOWN_TICKS):
        if tick:
            player.dash.advance(-right)
        assert player.dash.direction == right
        if tick <= PROTECTED_TICKS:
            player.take_damage(10)
            assert player.health == (100 if tick < PROTECTED_TICKS else 90)
    player.dash.advance(-right)
    assert player.dash.direction == -right
    player.respawn(player.position)
    assert not player.dash.active
    assert not player.dash.protected


def test_dash_respects_deck_footprint() -> None:
    """Stop a northward burst at the top corner without leaving a false trail."""
    player = Player(pygame.Vector2(18, 18), size=36)
    sprite = Mock()
    step_player(player, sprite, pygame.Vector2(), False, pygame.Vector2(0, -1))
    assert player.position == (18, 18)
    sprite.advance_trail.assert_called_once_with(None)


def test_afterimages_fade_without_mutating_shared_art() -> None:
    """Keep the original sprite intact and remove the trail after six ticks."""
    frame = pygame.Surface((10, 20), pygame.SRCALPHA)
    frame.fill("white")
    sprite = CharacterSprite({(1, 0): frame}, {})
    canvas = pygame.Surface((80, 80))
    viewport = pygame.Rect(10, 20, 80, 80)
    sprite.advance_trail(pygame.Vector2(40, 60))
    sprite.draw_trail(canvas, viewport)
    colour = canvas.get_at((30, 35))
    assert colour.b > colour.r
    assert frame.get_at((5, 10)) == pygame.Color("white")
    for _ in range(6):
        sprite.advance_trail(None)
    canvas.fill("black")
    sprite.draw_trail(canvas, viewport)
    assert canvas.get_at((30, 35)) == pygame.Color("black")
