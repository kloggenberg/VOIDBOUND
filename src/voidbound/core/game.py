import pygame

from voidbound.core import settings
from voidbound.core.camera import Camera
from voidbound.core.display import Display
from voidbound.core.lighting import Lighting
from voidbound.core.timing import FIXED_DT, FixedStepClock
from voidbound.progression.run import Run
from voidbound.ui.hud import PlayerHUD
from voidbound.world.world import build_world


def movement_input() -> pygame.Vector2:
    keys = pygame.key.get_pressed()
    left = keys[pygame.K_a] or keys[pygame.K_LEFT]
    right = keys[pygame.K_d] or keys[pygame.K_RIGHT]
    up = keys[pygame.K_w] or keys[pygame.K_UP]
    down = keys[pygame.K_s] or keys[pygame.K_DOWN]
    return pygame.Vector2(right - left, down - up)


def run() -> None:
    pygame.display.init()
    try:
        pygame.font.init()
        display = Display()
        hud = PlayerHUD()
        screen = display.canvas
        lighting = Lighting(screen.get_size())
        pygame.display.set_caption(settings.WINDOW_TITLE)
        simulation = FixedStepClock()
        clock = pygame.time.Clock()
        session = Run(
            build_world(settings.MAP_COLUMNS, settings.MAP_ROWS, settings.TILE_SIZE)
        )
        player = session.player
        camera = Camera(screen.get_size(), session.world.current.bounds)
        marker = pygame.Rect(0, 0, player.size, player.size)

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
            direction = movement_input()
            for _ in range(simulation.advance(elapsed_ms)):
                player.update(direction, FIXED_DT, bounds, walls)
                for enemy in room.enemies:
                    enemy.update_ai(player, FIXED_DT, bounds, walls)

            camera.bounds = bounds
            camera.follow(player.position)
            screen.fill(settings.BACKGROUND_COLOR)
            screen.blit(room.terrain, (0, 0), camera.viewport)
            player_center = camera.world_to_screen(player.position)
            lighting.apply(
                screen, camera.viewport, player_center, room.torches, elapsed_ms / 1000
            )
            for enemy in room.enemies:
                enemy_rect = pygame.Rect(0, 0, enemy.size, enemy.size)
                enemy_rect.center = camera.world_to_screen(enemy.position)
                pygame.draw.rect(screen, settings.ENEMY_COLOR, enemy_rect)
            marker.center = player_center
            pygame.draw.rect(screen, settings.PLAYER_COLOR, marker)
            hud.draw(screen, player)
            display.present()
    finally:
        pygame.quit()
