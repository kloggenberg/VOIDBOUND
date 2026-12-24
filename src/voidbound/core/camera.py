import pygame


class Camera:
    """Track a world-space viewport at the game's internal resolution."""

    def __init__(self, size: tuple[int, int], bounds: pygame.Rect) -> None:
        self.viewport = pygame.Rect((0, 0), size)
        self.bounds = bounds

    def follow(self, position: pygame.Vector2) -> None:
        self.viewport.center = round(position.x), round(position.y)
        self.viewport.clamp_ip(self.bounds)

    def world_to_screen(self, position: pygame.Vector2) -> tuple[int, int]:
        return (
            round(position.x) - self.viewport.left,
            round(position.y) - self.viewport.top,
        )
