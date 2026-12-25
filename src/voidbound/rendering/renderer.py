"""Compose world, entity and interface layers on the internal canvas."""

from weakref import WeakKeyDictionary

import pygame

from voidbound.core import settings
from voidbound.core.camera import Camera
from voidbound.progression.run import Run
from voidbound.rendering.lighting import Lighting
from voidbound.rendering.tiles import Terrain, render_terrain
from voidbound.ui.hud import PlayerHUD
from voidbound.world.tilemap import TileMap


class Renderer:
    """Render the active room without advancing the simulation.

    Static terrain is cached by map identity. Replace a changed map to
    refresh its artwork. Weak keys let discarded maps release their caches.
    """

    def __init__(self, canvas: pygame.Surface) -> None:
        """Prepare the camera, lights and HUD after font initialisation.

        Args:
            canvas: Internal surface owned by the display.
        """
        self.canvas = canvas
        self.camera = Camera(canvas.get_size(), canvas.get_rect())
        self.lighting = Lighting(canvas.get_size())
        self.hud = PlayerHUD()
        # Discard cached surfaces when their maps leave the run.
        self._terrain: WeakKeyDictionary[TileMap, Terrain] = WeakKeyDictionary()

    def draw(self, session: Run, dt: float) -> None:
        """Draw lit terrain, enemies, the player and finally the health panel.

        Args:
            session: Active run containing the player and current room.
            dt: Frame duration in seconds used to animate lighting.
        """
        room = session.world.current
        player = session.player
        grid = room.room.tilemap
        if grid not in self._terrain:
            self._terrain[grid] = render_terrain(grid)
        terrain = self._terrain[grid]

        camera = self.camera
        camera.bounds = room.bounds
        camera.follow(player.position)
        center = camera.world_to_screen(player.position)
        self.canvas.fill(settings.BACKGROUND_COLOR)
        self.canvas.blit(terrain.surface, (0, 0), camera.viewport)
        self.lighting.apply(self.canvas, camera.viewport, center, terrain.torches, dt)

        for enemy in room.enemies:
            rect = pygame.Rect(0, 0, enemy.size, enemy.size)
            rect.center = camera.world_to_screen(enemy.position)
            pygame.draw.rect(self.canvas, settings.ENEMY_COLOR, rect)
        marker = pygame.Rect(0, 0, player.size, player.size)
        marker.center = center
        pygame.draw.rect(self.canvas, settings.PLAYER_COLOR, marker)
        self.hud.draw(self.canvas, player)
