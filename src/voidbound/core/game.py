"""Drive input, fixed simulation ticks and frame presentation."""

import pygame

from voidbound.core import settings
from voidbound.core.display import Display
from voidbound.core.timing import FIXED_DT, FixedStepClock
from voidbound.progression.run import Run
from voidbound.rendering.renderer import Renderer
from voidbound.world.world import build_world


def movement_input() -> pygame.Vector2:
    """Combine held WASD and arrow keys into a movement request.

    Returns:
        An unnormalised vector with each component in {-1, 0, 1}. Opposing keys
        cancel. Positive Y points down the screen.
    """
    keys = pygame.key.get_pressed()
    left = keys[pygame.K_a] or keys[pygame.K_LEFT]
    right = keys[pygame.K_d] or keys[pygame.K_RIGHT]
    up = keys[pygame.K_w] or keys[pygame.K_UP]
    down = keys[pygame.K_s] or keys[pygame.K_DOWN]
    return pygame.Vector2(right - left, down - up)


def run() -> None:
    """Start a fresh run and release Pygame resources on exit.

    Poll events once per frame, reuse held input for all due simulation ticks
    and draw once, even on frames where no simulation tick is due.
    """
    pygame.display.init()
    try:
        pygame.font.init()
        display = Display()
        renderer = Renderer(display.canvas)
        pygame.display.set_caption(settings.WINDOW_TITLE)
        simulation = FixedStepClock()
        clock = pygame.time.Clock()
        session = Run(
            build_world(settings.MAP_COLUMNS, settings.MAP_ROWS, settings.TILE_SIZE)
        )
        player = session.player

        while True:
            elapsed_ms = clock.tick(settings.TARGET_FPS)
            for event in pygame.event.get():
                display.handle_event(event)
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return

            room = session.world.current
            bounds, walls = room.bounds, room.walls
            # Reuse held input across catch-up ticks. Handle window events only once.
            direction = movement_input()
            for _ in range(simulation.advance(elapsed_ms)):
                player.update(direction, FIXED_DT, bounds, walls)
                for enemy in room.enemies:
                    enemy.update_ai(player, FIXED_DT, bounds, walls)

            renderer.draw(session, elapsed_ms / 1000)
            display.present()
    finally:
        pygame.quit()
