"""Draw the turbine bay and animated scavenger at the showcase resolution."""

from math import exp, sin
from pathlib import Path

import pygame

from voidbound.rendering.lighting import _glow
from voidbound.showcase.projection import ART_SIZE, project

ASSETS = Path(__file__).parent
# Centres of the four wall lamps in the scaled background.
LAMPS = ((437, 168), (704, 89), (877, 97), (1178, 192))


def facing_index(delta: pygame.Vector2) -> int:
    """Quantise projected travel into clockwise octants starting at east."""
    return round(delta.as_polar()[1] / 45) % 8


def _sprites(sprinting: bool = False) -> dict[tuple[int, int], pygame.Surface]:
    """Pair the original diagonals with straight front, back and side views."""
    diagonal = "sprint_diagonal.png" if sprinting else "scavenger.png"
    cardinal = "sprint_cardinal.png" if sprinting else "cardinal.png"
    height_px = 110 if sprinting else 116
    frames = {}
    for name, angles in ((diagonal, (1, 7)), (cardinal, (2, 6, 0))):
        sheet = pygame.image.load(ASSETS / name).convert_alpha()
        width, height = sheet.get_width() // 4, sheet.get_height() // len(angles)
        for row, angle in enumerate(angles):
            for column in range(4):
                cell = sheet.subsurface((column * width, row * height, width, height))
                body = cell.subsurface(cell.get_bounding_rect(min_alpha=96))
                frame = pygame.transform.smoothscale(
                    body,
                    (
                        round(height_px * body.get_width() / body.get_height()),
                        height_px,
                    ),
                )
                frames[angle, column] = frame
                if angle not in (2, 6):
                    frames[(4 - angle) % 8, column] = pygame.transform.flip(
                        frame, True, False
                    )
    return frames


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


class Gait:
    """Track distance through a four-pose cycle separately from the render clock."""

    def __init__(self) -> None:
        """Start idle, facing the front right of the deck."""
        self.facing = 1
        self.phase = 0.0
        self.sprinting = False

    def advance(self, delta: pygame.Vector2, sprinting: bool) -> None:
        """Use actual displacement so blocked movement returns to the idle pose."""
        if delta.length_squared() <= 1e-8:
            self.phase = 0.0
            self.sprinting = False
            return
        self.facing = facing_index(delta)
        self.sprinting = sprinting
        # Running covers more ground per stride. Keep phase when changing pace.
        distance_per_pose = 30 if sprinting else 24
        self.phase = (self.phase + delta.length() / distance_per_pose) % 4


class BayView:
    """Cache artwork and update only presentation state as the player moves."""

    def __init__(self, canvas: pygame.Surface) -> None:
        """Prepare the room after SDL has created the window."""
        self.canvas = canvas
        self.backdrop = pygame.transform.smoothscale(
            pygame.image.load(ASSETS / "bay.png").convert(), ART_SIZE
        )
        self.walk_frames = _sprites()
        self.sprint_frames = _sprites(sprinting=True)
        self.gait = Gait()
        self.shadow = pygame.Surface((80, 26), pygame.SRCALPHA)
        pygame.draw.ellipse(self.shadow, (25, 14, 26, 115), self.shadow.get_rect())
        pygame.draw.ellipse(self.shadow, (20, 12, 18, 108), (14, 5, 52, 17))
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

    def draw(self, position: pygame.Vector2, dt: float) -> None:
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

        frames = self.sprint_frames if self.gait.sprinting else self.walk_frames
        sprite = frames[self.gait.facing, int(self.gait.phase)]
        x, y = round(feet.x) - viewport.x, round(feet.y) - viewport.y
        self.canvas.blit(self.shadow, self.shadow.get_rect(center=(x, y)))
        self.canvas.blit(sprite, sprite.get_rect(midbottom=(x, y + 5)))
        self.canvas.blit(self.tag, (20, 20))
