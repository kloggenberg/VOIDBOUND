"""Animate and draw a character at a projected foot position."""

from pathlib import Path

import pygame

Frames = dict[tuple[int, int], pygame.Surface]


def facing_index(delta: pygame.Vector2) -> int:
    """Quantise projected travel into clockwise octants starting at east."""
    return round(delta.as_polar()[1] / 45) % 8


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


def _sprites(assets: Path, sprinting: bool = False) -> Frames:
    """Pair the original diagonals with straight front, back and side views."""
    diagonal = "sprint_diagonal.png" if sprinting else "scavenger.png"
    cardinal = "sprint_cardinal.png" if sprinting else "cardinal.png"
    height_px = 110 if sprinting else 116
    frames = {}
    for name, angles in ((diagonal, (1, 7)), (cardinal, (2, 6, 0))):
        sheet = pygame.image.load(assets / name).convert_alpha()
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


class CharacterSprite:
    """Keep per-character animation state independent of the scene and camera."""

    def __init__(self, walk_frames: Frames, sprint_frames: Frames) -> None:
        """Use preloaded directional frames and prepare the contact shadow."""
        self.walk_frames = walk_frames
        self.sprint_frames = sprint_frames
        self.gait = Gait()
        self.shadow = pygame.Surface((80, 26), pygame.SRCALPHA)
        pygame.draw.ellipse(self.shadow, (25, 14, 26, 115), self.shadow.get_rect())
        pygame.draw.ellipse(self.shadow, (20, 12, 18, 108), (14, 5, 52, 17))

    @classmethod
    def scavenger(cls, assets: Path) -> "CharacterSprite":
        """Load the scavenger sheets once after display initialisation."""
        return cls(_sprites(assets), _sprites(assets, sprinting=True))

    def draw(self, canvas: pygame.Surface, feet: tuple[int, int]) -> None:
        """Anchor the shadow and current pose at the supplied canvas position."""
        frames = self.sprint_frames if self.gait.sprinting else self.walk_frames
        sprite = frames[self.gait.facing, int(self.gait.phase)]
        x, y = feet
        canvas.blit(self.shadow, self.shadow.get_rect(center=(x, y)))
        canvas.blit(sprite, sprite.get_rect(midbottom=(x, y + 5)))
