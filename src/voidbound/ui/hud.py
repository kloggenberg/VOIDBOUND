"""Draw health indicators in canvas coordinates after world lighting."""

import pygame

from voidbound.entities.player import Player

HEALTH_COLOR = "#e74662"
TRACK_COLOR = "#432336"


class PlayerHUD:
    """Display the current health fraction and exact hit points.

    Attributes:
        font: Pygame font used for the numeric health label.
        bar: Full track rectangle, independent of the current health.
    """

    def __init__(self) -> None:
        """Prepare the health track and font after Pygame font initialisation."""
        self.font = pygame.font.Font(None, 18)
        self.bar = pygame.Rect(14, 14, 100, 10)

    def draw(self, screen: pygame.Surface, player: Player) -> None:
        """Paint a fixed health panel, keeping one pixel for any positive HP.

        Args:
            screen: Internal canvas to draw on.
            player: Source of current and maximum health.
        """
        panel = pygame.Rect(8, 8, 196, 22)
        pygame.draw.rect(screen, "#130f1d", panel)
        pygame.draw.rect(screen, "#827198", panel, 1)
        pygame.draw.rect(screen, TRACK_COLOR, self.bar)

        if player.health > 0:
            fill = self.bar.copy()
            fill.width = max(
                1, round(self.bar.width * player.health / player.max_health)
            )
            pygame.draw.rect(screen, HEALTH_COLOR, fill)
            pygame.draw.line(
                screen, "#ff8992", fill.topleft, (fill.right - 1, fill.top)
            )

        label = self.font.render(
            f"HP {player.health}/{player.max_health}", False, "#fff1e5"
        )
        screen.blit(label, label.get_rect(midright=(panel.right - 6, panel.centery)))
