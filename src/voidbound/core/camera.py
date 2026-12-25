"""Convert world positions to pixels on the internal canvas."""

import pygame


class Camera:
    """Track a rectangular view of the active room.

    Attributes:
        viewport: Visible rectangle in world pixels.
        bounds: Room limits used when following the player.
    """

    def __init__(self, size: tuple[int, int], bounds: pygame.Rect) -> None:
        """Create a viewport at the world origin.

        Args:
            size: Internal canvas width and height in pixels.
            bounds: Rectangle enclosing the active room.
        """
        self.viewport = pygame.Rect((0, 0), size)
        self.bounds = bounds

    def follow(self, position: pygame.Vector2) -> None:
        """Centre on the nearest pixel and clamp the viewport to the room.

        Args:
            position: World-space target. Its fractional position is preserved.
        """
        self.viewport.center = round(position.x), round(position.y)
        self.viewport.clamp_ip(self.bounds)

    def world_to_screen(self, position: pygame.Vector2) -> tuple[int, int]:
        """Project a point through the current viewport.

        Args:
            position: Point in world pixels.

        Returns:
            Integer canvas coordinates before window scaling.
        """
        return (
            round(position.x) - self.viewport.left,
            round(position.y) - self.viewport.top,
        )
