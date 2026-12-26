"""Present a fixed-resolution canvas in a resizable or fullscreen window."""

import pygame

from voidbound.core import settings


class Display:
    """Manage window modes while keeping game coordinates stable.

    Attributes:
        canvas: Internal drawing surface shared with the renderer.
        window: Current Pygame display surface.
        window_size: Windowed dimensions to restore after fullscreen.
        fullscreen: Whether the desktop display mode is active.
    """

    def __init__(
        self,
        canvas_size: tuple[int, int] = settings.INTERNAL_SIZE,
        *,
        integer_scale: bool = True,
    ) -> None:
        """Open the resizable window and allocate the internal canvas.

        Args:
            canvas_size: Drawing resolution before scaling to the physical window.
            integer_scale: Restrict enlargement to whole multiples for pixel art.
        """
        self.integer_scale = integer_scale
        self.window_size = settings.WINDOW_SIZE
        self.fullscreen = False
        self.window = pygame.display.set_mode(self.window_size, pygame.RESIZABLE)
        self.canvas = pygame.Surface(canvas_size)

    def handle_event(self, event: pygame.event.Event) -> None:
        """Toggle fullscreen on F11 and enforce the minimum window size.

        Args:
            event: Event from the main loop. Other event types are ignored.
        """
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
            if self.fullscreen:
                self.window = pygame.display.set_mode(
                    self.window_size, pygame.RESIZABLE
                )
                # Some drivers keep the desktop dimensions when leaving fullscreen.
                if self.window.get_size() != self.window_size:
                    self.window = pygame.display.set_mode(
                        self.window_size, pygame.RESIZABLE
                    )
            else:
                self.window_size = self.window.get_size()
                self.window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
            self.fullscreen = not self.fullscreen
        elif event.type == pygame.WINDOWRESIZED and not self.fullscreen:
            # Pygame resizes the window surface automatically.
            width, height = self.window.get_size()
            minimum = self.canvas.get_size()
            if width < minimum[0] or height < minimum[1]:
                size = max(width, minimum[0]), max(height, minimum[1])
                self.window = pygame.display.set_mode(size, pygame.RESIZABLE)

    def canvas_rect(self) -> pygame.Rect:
        """Return the window rectangle shared by presentation and pointer input."""
        width, height = self.window.get_size()
        w, h = self.canvas.get_size()
        scale = min(width // w, height // h)
        if self.integer_scale and scale >= 1:
            target = pygame.Rect(0, 0, w * scale, h * scale)
            target.center = self.window.get_rect().center
        else:
            target = self.canvas.get_rect().fit(self.window.get_rect())
        return target

    def window_to_canvas(self, point: tuple[int, int]) -> pygame.Vector2 | None:
        """Undo window scaling and ignore pointer positions in the borders."""
        target = self.canvas_rect()
        if not target.collidepoint(point):
            return None
        return pygame.Vector2(
            (point[0] - target.left) * self.canvas.get_width() / target.width,
            (point[1] - target.top) * self.canvas.get_height() / target.height,
        )

    def present(self) -> None:
        """Scale and centre the canvas, clear unused space and flip the display."""
        target = self.canvas_rect()
        self.window.fill("black")
        if target.width and target.height:
            pygame.transform.scale(
                self.canvas, target.size, self.window.subsurface(target)
            )
        pygame.display.flip()
