"""Check rendering boundaries across frames and layout changes."""

from unittest.mock import patch

import pygame

from voidbound.core import settings
from voidbound.progression.run import Run
from voidbound.rendering.renderer import Renderer
from voidbound.rendering.tiles import render_terrain
from voidbound.world.world import build_world


def test_terrain_is_cached_per_map_and_rebuilt_for_a_new_world() -> None:
    """Reuse visited terrain and rebuild it for a distinct map of the same size."""
    pygame.font.init()
    try:
        renderer = Renderer(pygame.Surface(settings.INTERNAL_SIZE))
        with patch(
            "voidbound.rendering.renderer.render_terrain", wraps=render_terrain
        ) as bake:
            session = Run(build_world(40, 24, 32))
            assert bake.call_count == 0
            renderer.draw(session, 0.016)
            renderer.draw(session, 0.016)
            assert bake.call_count == 1
            session.enter_room("chamber")
            renderer.draw(session, 0.016)
            session.enter_room("arena")
            renderer.draw(session, 0.016)
            assert bake.call_count == 2
            session.replace_world(build_world(40, 24, 32))
            renderer.draw(session, 0.016)
            assert bake.call_count == 3
    finally:
        pygame.font.quit()


def test_drawing_leaves_simulation_unchanged() -> None:
    """Ensure a render frame cannot advance combat timers or move the player."""
    pygame.font.init()
    try:
        session = Run(build_world(40, 24, 32))
        renderer = Renderer(pygame.Surface(settings.INTERNAL_SIZE))
        enemy = session.world.current.enemies[0]
        enemy.position.update(session.player.position)
        session.player.take_damage(10)
        cooldown = session.player.invulnerability_remaining
        position = session.player.position.copy()
        renderer.draw(session, 1.0)
        assert session.player.position == position
        assert session.player.health == 90
        assert session.player.invulnerability_remaining == cooldown
        assert enemy.attack_remaining == 0
    finally:
        pygame.font.quit()
