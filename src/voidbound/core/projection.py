"""Map room-local movement to a symmetric diamond before camera translation."""

from dataclasses import dataclass
from math import sqrt

import pygame


@dataclass(frozen=True)
class DeckProjection:
    """Project a rectangular world onto a diamond with adjustable perspective.

    Attributes:
        world_size: Width and height of the movement grid in world pixels.
        top: Artwork coordinates of the corner at world origin.
        half_width: Horizontal distance from the centre to either side.
        far_drop: Vertical distance from the top corner to the side corners.
        near_drop: Vertical distance from the side corners to the bottom.
    """

    world_size: tuple[int, int]
    top: tuple[float, float]
    half_width: float
    far_drop: float
    near_drop: float

    def __post_init__(self) -> None:
        """Reject collapsed grids and diamonds with ambiguous inverses."""
        if min(*self.world_size, self.half_width, self.far_drop, self.near_drop) <= 0:
            raise ValueError("World dimensions and projected spans must be positive")

    def project(self, position: pygame.Vector2) -> pygame.Vector2:
        """Map a world position to its foot position in the artwork."""
        width, height = self.world_size
        u, v = position.x / width, position.y / height
        gain = self.near_drop - self.far_drop
        return pygame.Vector2(
            self.top[0] + self.half_width * (u - v),
            self.top[1] + self.far_drop * (u + v) + gain * u * v,
        )

    def unproject(self, feet: pygame.Vector2) -> pygame.Vector2:
        """Recover the world position from projected feet before camera offset."""
        difference = (feet.x - self.top[0]) / self.half_width
        gain = self.near_drop - self.far_drop
        height = feet.y - self.top[1] + gain * difference**2 / 4
        # Solve for u + v. Rationalising the root also handles equal edge slopes.
        total = 2 * height / (sqrt(self.far_drop**2 + gain * height) + self.far_drop)
        width, depth = self.world_size
        return pygame.Vector2(
            (total + difference) * width / 2, (total - difference) * depth / 2
        )

    def steering(
        self, keys: pygame.Vector2, position: pygame.Vector2, dt: float, speed: float
    ) -> pygame.Vector2:
        """Convert a requested screen speed into a world velocity for one tick."""
        if not keys.length_squared() or dt <= 0 or speed == 0:
            return pygame.Vector2()
        target = self.project(position) + keys.normalize() * speed * dt
        return (self.unproject(target) - position) / dt
