"""Draw the turbine bay and animated scavenger at the showcase resolution."""

from math import exp, sin
from pathlib import Path

import pygame

from voidbound.rendering.character import CharacterSprite
from voidbound.rendering.lighting import _glow
from voidbound.showcase.projection import ART_SIZE, project

ASSETS = Path(__file__).parent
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


class BayView:
    """Cache artwork and update only presentation state as the player moves."""

    def __init__(self, canvas: pygame.Surface) -> None:
        """Prepare the room after SDL has created the window."""
        self.canvas = canvas
        self.backdrop = pygame.transform.smoothscale(
            pygame.image.load(ASSETS / "bay.png").convert(), ART_SIZE
        )
        self.glows = [_glow(106, (i, i // 2, i // 8)) for i in range(14, 56, 5)]
        self.tag = _sector_tag()
        self.offset = pygame.Vector2(128, 52)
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
        target = self.canvas.get_rect(center=(round(feet.x), round(feet.y) - 55))
        target.clamp_ip(self.backdrop.get_rect())
        self.offset += (pygame.Vector2(target.topleft) - self.offset) * (
            1 - exp(-7 * dt)
        )
        viewport = self.canvas.get_rect(
            topleft=(round(self.offset.x), round(self.offset.y))
        )
        self.canvas.blit(self.backdrop, (0, 0), viewport)
        self._atmosphere(viewport)

        character.draw(
            self.canvas, (round(feet.x) - viewport.x, round(feet.y) - viewport.y)
        )
        self.canvas.blit(self.tag, (20, 20))
