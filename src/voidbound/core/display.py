import pygame

from voidbound.core import settings


class Display:
    def __init__(self) -> None:
        self.window_size = settings.WINDOW_SIZE
        self.fullscreen = False
        self.window = pygame.display.set_mode(self.window_size, pygame.RESIZABLE)
        self.canvas = pygame.Surface(settings.INTERNAL_SIZE)

    def handle_event(self, event: pygame.event.Event) -> None:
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
            minimum = settings.INTERNAL_SIZE
            if width < minimum[0] or height < minimum[1]:
                size = max(width, minimum[0]), max(height, minimum[1])
                self.window = pygame.display.set_mode(size, pygame.RESIZABLE)

    def present(self) -> None:
        width, height = self.window.get_size()
        w, h = self.canvas.get_size()
        scale = max(1, min(width // w, height // h))
        target = pygame.Rect(0, 0, w * scale, h * scale)
        if width < w or height < h:
            # Fit unusually small displays or a transient resize frame.
            ratio = min(width / w, height / h)
            target.size = int(w * ratio), int(h * ratio)
        target.center = self.window.get_rect().center
        self.window.fill("black")
        if target.width and target.height:
            pygame.transform.scale(
                self.canvas, target.size, self.window.subsurface(target)
            )
        pygame.display.flip()
