"""Load display-ready artwork and reuse prepared surfaces within a game session."""

from pathlib import Path

import pygame

Frames = dict[tuple[int, int], pygame.Surface]


class AssetManager:
    """Share artwork for one display session. Copy surfaces before modifying them."""

    def __init__(self, root: Path) -> None:
        """Resolve asset names relative to the supplied artwork directory."""
        self.root = root
        self._images: dict[
            tuple[str, bool, tuple[int, int] | None], pygame.Surface
        ] = {}
        self._scavenger: dict[bool, Frames] = {}

    def _load(self, name: str, *, alpha: bool) -> pygame.Surface:
        """Convert an image to the active display format after window creation."""
        surface = pygame.image.load(self.root / name)
        return surface.convert_alpha() if alpha else surface.convert()

    def image(
        self, name: str, *, alpha: bool = True, size: tuple[int, int] | None = None
    ) -> pygame.Surface:
        """Cache the final surface for each filename, transparency mode and size."""
        key = name, alpha, size
        if key not in self._images:
            surface = self._load(name, alpha=alpha)
            if size is not None:
                surface = pygame.transform.smoothscale(surface, size)
            self._images[key] = surface
        return self._images[key]

    def scavenger_frames(self, *, sprinting: bool = False) -> Frames:
        """Cache the finished poses so the full source sheets can be released."""
        if sprinting not in self._scavenger:
            self._scavenger[sprinting] = self._prepare_scavenger(sprinting)
        return self._scavenger[sprinting]

    def _prepare_scavenger(self, sprinting: bool) -> Frames:
        """Pair the original diagonals with straight front, back and side views."""
        diagonal = "sprint_diagonal.png" if sprinting else "scavenger.png"
        cardinal = "sprint_cardinal.png" if sprinting else "cardinal.png"
        height_px = 110 if sprinting else 116
        frames = {}
        for name, angles in ((diagonal, (1, 7)), (cardinal, (2, 6, 0))):
            sheet = self._load(name, alpha=True)
            width, height = sheet.get_width() // 4, sheet.get_height() // len(angles)
            for row, angle in enumerate(angles):
                for column in range(4):
                    cell = sheet.subsurface(
                        (column * width, row * height, width, height)
                    )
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
