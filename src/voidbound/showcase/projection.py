"""Configure Sector 03 geometry and movement speeds for the painted bay."""

import pygame

from voidbound.core.projection import DeckProjection

DECK = pygame.Rect(0, 0, 512, 512)
ART_SIZE = (1536, 864)
WALK_SPEED = 220.0
SPRINT_SPEED = WALK_SPEED * 1.6

PROJECTION = DeckProjection(
    world_size=DECK.size,
    top=(ART_SIZE[0] / 2, 167),
    half_width=744,
    far_drop=270,
    near_drop=396,
)
project = PROJECTION.project
unproject = PROJECTION.unproject


def aim_target(pointer: pygame.Vector2, viewport: pygame.Rect) -> pygame.Vector2:
    """Undo camera translation before mapping the canvas pointer to the floor."""
    return unproject(pointer + pygame.Vector2(viewport.topleft))


def steering(
    keys: pygame.Vector2,
    position: pygame.Vector2,
    dt: float,
    *,
    sprinting: bool = False,
) -> pygame.Vector2:
    """Convert a walk or sprint step to world velocity at any heading."""
    speed = SPRINT_SPEED if sprinting else WALK_SPEED
    return PROJECTION.steering(keys, position, dt, speed)
