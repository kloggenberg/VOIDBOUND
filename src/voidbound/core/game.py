import pygame

from voidbound.core import settings
from voidbound.core.camera import Camera
from voidbound.core.display import Display
from voidbound.entities.player import Player
from voidbound.ui.hud import PlayerHUD
from voidbound.world.dungeon import build_dungeon
from voidbound.world.spawning import spawn_enemies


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
        pygame.display.set_caption(settings.WINDOW_TITLE)
        clock = pygame.time.Clock()
        room = build_dungeon(
            settings.MAP_COLUMNS, settings.MAP_ROWS, settings.TILE_SIZE
        )
        terrain = room.tilemap.render()
        bounds = terrain.get_rect()
        camera = Camera(screen.get_size(), bounds)
        walls = room.tilemap.wall_rects(bounds.topleft)
        player = Player(pygame.Vector2(room.player_spawn))
        enemies = spawn_enemies(room)
        marker = pygame.Rect(0, 0, player.size, player.size)

        while True:
            dt = clock.tick(settings.TARGET_FPS) / 1000
            for event in pygame.event.get():
                display.handle_event(event)
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return

            player.update(movement_input(), dt, bounds, walls)
            for enemy in enemies:
                enemy.update_ai(player, dt, bounds, walls)
            camera.follow(player.position)
            screen.fill(settings.BACKGROUND_COLOR)
            screen.blit(terrain, (0, 0), camera.viewport)
            for enemy in enemies:
                enemy_rect = pygame.Rect(0, 0, enemy.size, enemy.size)
                enemy_rect.center = camera.world_to_screen(enemy.position)
                pygame.draw.rect(screen, settings.ENEMY_COLOR, enemy_rect)
            marker.center = camera.world_to_screen(player.position)
            pygame.draw.rect(screen, settings.PLAYER_COLOR, marker)
            hud.draw(screen, player)
            display.present()
    finally:
        pygame.quit()
