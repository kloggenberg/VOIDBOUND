from math import ceil

import pygame


def resolve_walls(
    start: pygame.Vector2,
    target: pygame.Vector2,
    size: int,
    walls: tuple[pygame.Rect, ...],
) -> None:
    """Adjust the target in place, sliding along solid tiles."""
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

        target.y += step.y
        for wall in walls:
            if target.x + half <= wall.left or target.x - half >= wall.right:
                continue
            if wall.top - half < target.y < wall.bottom + half:
                target.y = wall.top - half if step.y > 0 else wall.bottom + half
