"""Map the square movement grid to the four corners of the painted platform."""

from math import sqrt

import pygame

# The nearer edge of the painted deck is steeper than the far edge.
# A bilinear projection keeps all four edges aligned without changing physics.
DECK = pygame.Rect(0, 0, 512, 512)
ART_SIZE = (1536, 864)
DECK_TOP = 167
WALK_SPEED = 220.0  # Pixels per second on the projected deck.
SPRINT_SPEED = WALK_SPEED * 1.6
HALF_WIDTH = 744
FAR_SLOPE = 270
NEAR_GAIN = 126


def project(position: pygame.Vector2) -> pygame.Vector2:
    """Return foot coordinates in the artwork for a world-space position."""
    u, v = position / DECK.width
    return pygame.Vector2(
        ART_SIZE[0] / 2 + HALF_WIDTH * (u - v),
        DECK_TOP + FAR_SLOPE * (u + v) + NEAR_GAIN * u * v,
    )


def unproject(feet: pygame.Vector2) -> pygame.Vector2:
    """Recover a grid position from a point on the painted platform.

    Horizontal position gives u - v. Substitute that difference into
    the height equation and take the positive root for u + v.
    """
    difference = (feet.x - ART_SIZE[0] / 2) / HALF_WIDTH
    height = feet.y - DECK_TOP + NEAR_GAIN * difference**2 / 4
    total = 2 * (sqrt(FAR_SLOPE**2 + NEAR_GAIN * height) - FAR_SLOPE) / NEAR_GAIN
    return pygame.Vector2(total + difference, total - difference) * (DECK.width / 2)


def steering(
    keys: pygame.Vector2,
    position: pygame.Vector2,
    dt: float,
    *,
    sprinting: bool = False,
) -> pygame.Vector2:
    """Convert a walk or sprint step to world velocity at any heading."""
    if not keys.length_squared() or dt <= 0:
        return pygame.Vector2()
    speed = SPRINT_SPEED if sprinting else WALK_SPEED
    target = project(position) + keys.normalize() * speed * dt
    return (unproject(target) - position) / dt
