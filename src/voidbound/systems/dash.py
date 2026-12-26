"""Track one directional burst on the fixed simulation clock."""

from dataclasses import dataclass, field

import pygame

from voidbound.core.timing import FIXED_DT

DURATION = 9
PROTECTED_TICKS = 6
COOLDOWN_TICKS = 45
SPEED = 150 / (DURATION * FIXED_DT)


@dataclass
class Dash:
    """Lock a screen heading for one burst and count cooldown from launch."""

    direction: pygame.Vector2 = field(default_factory=pygame.Vector2)
    remaining: int = 0

    @property
    def active(self) -> bool:
        """Report whether this tick uses dash movement."""
        return self.remaining > COOLDOWN_TICKS - DURATION

    @property
    def protected(self) -> bool:
        """Block incoming damage during the opening ticks only."""
        return self.remaining > COOLDOWN_TICKS - PROTECTED_TICKS

    def advance(self, request: pygame.Vector2 | None) -> None:
        """Consume a single press on this tick, dropping requests during cooldown."""
        self.remaining = max(0, self.remaining - 1)
        if not self.remaining and request is not None and request.length_squared():
            self.direction = request.normalize()
            self.remaining = COOLDOWN_TICKS
