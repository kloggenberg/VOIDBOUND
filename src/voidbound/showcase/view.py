"""Draw the turbine bay and animated scavenger at the showcase resolution."""

from math import sin

import pygame

from voidbound.core.camera import Camera
from voidbound.rendering.assets import AssetManager
from voidbound.rendering.character import CharacterSprite
from voidbound.rendering.lighting import _glow
from voidbound.showcase.projection import ART_SIZE, project

# Centres of the four wall lamps in the scaled background.
LAMPS = ((437, 168), (704, 89), (877, 97), (1178, 192))


def _sector_tag() -> pygame.Surface:
    """Build a small fixed telemetry panel outside the walkable area at spawn."""
    tag = pygame.Surface((242, 53), pygame.SRCALPHA)
    tag.fill((11, 24, 32, 226))
    tag.fill("#ff932f", (0, 0, 4, 53))
    small = pygame.font.Font(None, 17)
    large = pygame.font.Font(None, 26)
    tag.blit(small.render("VOIDBOUND   /   SECTOR 03", True, "#78ebed"), (16, 8))
    tag.blit(large.render("COOLANT RIB   //   A", True, "#f6e7c7"), (15, 24))
    return tag


def draw_reticle(canvas: pygame.Surface, pointer: pygame.Vector2) -> None:
    """Draw four outlined cyan ticks around an unobstructed aim point."""
    x, y = round(pointer.x), round(pointer.y)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        tick = pygame.Rect(0, 0, 6 if dx else 2, 6 if dy else 2)
        tick.center = x + dx * 8, y + dy * 8
        pygame.draw.rect(canvas, "#10232b", tick.inflate(2, 2))
        pygame.draw.rect(canvas, "#39e5ef", tick)


class BayView:
    """Cache artwork and update only presentation state as the player moves."""

    def __init__(self, canvas: pygame.Surface, assets: AssetManager) -> None:
        """Prepare the room after SDL has created the window."""
        self.canvas = canvas
        self.backdrop = assets.image("bay.png", alpha=False, size=ART_SIZE)
        self.glows = [_glow(106, (i, i // 2, i // 8)) for i in range(14, 56, 5)]
        self.tag = _sector_tag()
        self.camera = Camera(
            canvas.get_size(), self.backdrop.get_rect(), origin=(128, 52)
        )
        self.time = 0.0

    def _atmosphere(self, viewport: pygame.Rect) -> None:
        """Anchor warm flicker and drifting dust to the bay."""
        for index, (x, y) in enumerate(LAMPS):
            pulse = sin(self.time * 5 + index) + sin(self.time * 11 - index)
            halo = self.glows[round(4 + pulse * 2)]
            rect = halo.get_rect(center=(x - viewport.x, y - viewport.y))
            self.canvas.blit(halo, rect, special_flags=pygame.BLEND_RGB_ADD)
        for i in range(65):
            px = (i * 379 + sin(self.time + i) * 15) % ART_SIZE[0]
            py = (i * 71 - self.time * (5 + i % 7)) % ART_SIZE[1]
            if sin(i + self.time * 1.2) > 0:
                point = round(px) - viewport.x, round(py) - viewport.y
                pygame.draw.circle(self.canvas, "#ffdaa1", point, 1)

    def draw(
        self, position: pygame.Vector2, dt: float, character: CharacterSprite
    ) -> None:
        """Follow the player, keeping the background edges outside the window."""
        self.time += dt
        feet = project(position)
        self.camera.follow_smoothly(feet, dt, rate=7, look_up=55)
        viewport = self.camera.viewport
        self.canvas.blit(self.backdrop, (0, 0), viewport)
        self._atmosphere(viewport)

        character.draw_trail(self.canvas, viewport)
        character.draw(self.canvas, self.camera.world_to_screen(feet))
        self.canvas.blit(self.tag, (20, 20))
