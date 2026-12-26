"""Animate and draw a character at a projected foot position."""

import pygame

from voidbound.rendering.assets import AssetManager, Frames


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


class CharacterSprite:
    """Keep per-character animation state independent of the scene and camera."""

    def __init__(self, walk_frames: Frames, sprint_frames: Frames) -> None:
        """Use preloaded directional frames and prepare the contact shadow."""
        self.walk_frames = walk_frames
        self.sprint_frames = sprint_frames
        self.gait = Gait()
        self._trail: list[tuple[pygame.Vector2, pygame.Surface]] = []
        self.shadow = pygame.Surface((80, 26), pygame.SRCALPHA)
        pygame.draw.ellipse(self.shadow, (25, 14, 26, 115), self.shadow.get_rect())
        pygame.draw.ellipse(self.shadow, (20, 12, 18, 108), (14, 5, 52, 17))

    @classmethod
    def scavenger(cls, assets: AssetManager) -> "CharacterSprite":
        """Share prepared artwork while keeping gait state local to this character."""
        return cls(assets.scavenger_frames(), assets.scavenger_frames(sprinting=True))

    def _pose(self) -> pygame.Surface:
        """Select the current shared frame."""
        frames = self.sprint_frames if self.gait.sprinting else self.walk_frames
        return frames[self.gait.facing, int(self.gait.phase)]

    def advance_trail(self, feet: pygame.Vector2 | None) -> None:
        """Fade old poses each tick and optionally stamp a cyan silhouette."""
        for _, image in self._trail:
            image.set_alpha(max(0, (image.get_alpha() or 0) - 14))
        self._trail = [entry for entry in self._trail if entry[1].get_alpha()]
        if feet is not None:
            image = self._pose().copy()
            image.fill((57, 229, 239), special_flags=pygame.BLEND_RGB_MAX)
            image.fill((57, 229, 239), special_flags=pygame.BLEND_RGB_MIN)
            image.set_alpha(84)
            self._trail.append((feet.copy(), image))

    def draw_trail(self, canvas: pygame.Surface, viewport: pygame.Rect) -> None:
        """Keep afterimages anchored to the deck as the camera follows."""
        for feet, image in self._trail:
            anchor = round(feet.x) - viewport.x, round(feet.y) - viewport.y + 5
            canvas.blit(image, image.get_rect(midbottom=anchor))

    def draw(self, canvas: pygame.Surface, feet: tuple[int, int]) -> None:
        """Anchor the shadow and current pose at the supplied canvas position."""
        sprite = self._pose()
        x, y = feet
        canvas.blit(self.shadow, self.shadow.get_rect(center=(x, y)))
        canvas.blit(sprite, sprite.get_rect(midbottom=(x, y + 5)))
