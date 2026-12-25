"""Resolve square entity movement against axis-aligned world geometry."""

from math import ceil

import pygame


def resolve_walls(
    start: pygame.Vector2,
    target: pygame.Vector2,
    size: int,
    walls: tuple[pygame.Rect, ...],
) -> None:
    """Clip a proposed move in place and allow sliding along obstacles.

    Resolve X first, then test Y with the corrected X position. Touching
    edges are allowed so a character can move parallel to a wall.

    Args:
        start: Original centre in world pixels, outside solid tiles.
        target: Proposed centre. Receives the resolved position in place.
        size: Positive side length of the square hitbox in pixels.
        walls: Solid rectangles in the same coordinate space.
    """
    if not walls or start == target:
        return

    half = size / 2
    delta = target - start
    # Limit each step so a long frame cannot skip a narrow wall.
    steps = max(1, ceil(max(abs(delta.x), abs(delta.y)) / half))
    step = delta / steps
    target.update(start)
    for _ in range(steps):
        target.x += step.x
        for wall in walls:
            if target.y + half <= wall.top or target.y - half >= wall.bottom:
                continue
            if wall.left - half < target.x < wall.right + half:
                target.x = wall.left - half if step.x > 0 else wall.right + half

        # Use the resolved X position so diagonal motion can slide along a wall.
        target.y += step.y
        for wall in walls:
            if target.x + half <= wall.left or target.x - half >= wall.right:
                continue
            if wall.top - half < target.y < wall.bottom + half:
                target.y = wall.top - half if step.y > 0 else wall.bottom + half
