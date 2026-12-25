"""Check the health display against changes in player state."""

import pygame

from voidbound.entities.player import Player
from voidbound.ui.hud import HEALTH_COLOR, TRACK_COLOR, PlayerHUD


def test_health_bar_tracks_damage_healing_and_respawn() -> None:
    """Compare filled bar width to the current fraction of maximum health."""
    pygame.font.init()
    try:
        hud = PlayerHUD()
        screen = pygame.Surface((640, 360))
        player = Player(pygame.Vector2(100, 100), max_health=80)
        bar = hud.bar

        def filled_pixels() -> int:
            """Redraw the panel and count health-coloured pixels across its centre."""
            hud.draw(screen, player)
            return sum(
                screen.get_at((x, bar.centery)) == pygame.Color(HEALTH_COLOR)
                for x in range(bar.left, bar.right)
            )

        assert filled_pixels() == bar.width
        player.take_damage(40)
        assert filled_pixels() == bar.width // 2
        player.heal(20)
        assert filled_pixels() == bar.width * 3 // 4
        player.update(pygame.Vector2(), 1, screen.get_rect())
        player.take_damage(80)
        assert filled_pixels() == 0
        assert screen.get_at(bar.center) == pygame.Color(TRACK_COLOR)
        player.respawn(pygame.Vector2(400, 200))
        assert filled_pixels() == bar.width
    finally:
        pygame.font.quit()
