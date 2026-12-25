from math import sin

import pygame

from voidbound.core import settings


def _glow(radius: int, color: tuple[int, int, int]) -> pygame.Surface:
    """Build a reusable radial gradient with a soft outer edge."""
    surface = pygame.Surface((radius * 2, radius * 2))
    for r in range(radius, 0, -1):
        intensity = (1 - (r / radius) ** 2) ** 3
        tint = tuple(round(channel * intensity) for channel in color)
        pygame.draw.circle(surface, tint, (radius, radius), r)
    return surface


class Lighting:
    def __init__(self, size: tuple[int, int]) -> None:
        self.mask = pygame.Surface(size)
        self.player_light = _glow(settings.PLAYER_LIGHT_RADIUS, (135, 135, 100))
        self.torch_light = _glow(settings.TORCH_LIGHT_RADIUS, (135, 113, 65))
        self.halos = [
            _glow(settings.TORCH_LIGHT_RADIUS, (strength, strength // 2, strength // 8))
            for strength in range(40, 57, 2)
        ]
        self.time = 0.0

    def apply(
        self,
        canvas: pygame.Surface,
        viewport: pygame.Rect,
        player_center: tuple[int, int],
        torches: list[tuple[int, int]],
        dt: float,
    ) -> None:
        self.time += dt
        self.mask.fill(settings.AMBIENT_LIGHT)
        add = pygame.BLEND_RGB_ADD
        player_rect = self.player_light.get_rect(center=player_center)
        self.mask.blit(self.player_light, player_rect, special_flags=add)

        # Restore terrain detail near flames before adding their warm tint.
        visible = []
        for x, y in torches:
            center = x - viewport.left, y - viewport.top
            rect = self.torch_light.get_rect(center=center)
            if not self.mask.get_rect().colliderect(rect):
                continue
            self.mask.blit(self.torch_light, rect, special_flags=add)
            phase = x * 0.13 + y * 0.31
            pulse = sin(self.time * 7 + phase) + sin(self.time * 13 - phase)
            visible.append((self.halos[round(4 + 2 * pulse)], rect))

        canvas.blit(self.mask, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
        for halo, rect in visible:
            canvas.blit(halo, rect, special_flags=add)
