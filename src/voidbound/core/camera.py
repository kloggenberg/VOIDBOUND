"""Track targets in room or projected artwork coordinates."""

from math import exp

import pygame


class Camera:
    """Track a rectangular view of the active room.

    Attributes:
        viewport: Visible rectangle in the same coordinates as the target.
        bounds: Room limits used when following the player.
    """

    def __init__(
        self,
        size: tuple[int, int],
        bounds: pygame.Rect,
        *,
        origin: tuple[int, int] = (0, 0),
    ) -> None:
        """Create a viewport at the requested starting point.

        Args:
            size: Internal canvas width and height in pixels.
            bounds: Rectangle enclosing the active room.
            origin: Initial top-left corner before clamping.
        """
        self.viewport = pygame.Rect(origin, size).clamp(bounds)
        self.bounds = bounds
        self._offset = pygame.Vector2(self.viewport.topleft)

    def follow(self, position: pygame.Vector2) -> None:
        """Centre on the nearest pixel and clamp the viewport to the room.

        Args:
            position: World-space target. Its fractional position is preserved.
        """
        self.viewport.center = round(position.x), round(position.y)
        self.viewport.clamp_ip(self.bounds)
        self._offset.update(self.viewport.topleft)

    def follow_smoothly(
        self, position: pygame.Vector2, dt: float, *, rate: float, look_up: int = 0
    ) -> None:
        """Ease towards a clamped target while retaining subpixel movement.

        Args:
            position: Target in the same coordinates as the camera bounds.
            dt: Elapsed frame time in seconds.
            rate: Exponential response rate per second.
            look_up: Pixels above the target to centre in the viewport.
        """
        target = self.viewport.copy()
        target.center = round(position.x), round(position.y) - look_up
        target.clamp_ip(self.bounds)
        weight = 1 - exp(-max(0.0, rate) * max(0.0, dt))
        self._offset += (pygame.Vector2(target.topleft) - self._offset) * weight
        self.viewport.topleft = round(self._offset.x), round(self._offset.y)

    def world_to_screen(self, position: pygame.Vector2) -> tuple[int, int]:
        """Project a point through the current viewport.

        Args:
            position: Point in room or projected artwork coordinates.

        Returns:
            Integer canvas coordinates before window scaling.
        """
        return (
            round(position.x) - self.viewport.left,
            round(position.y) - self.viewport.top,
        )
