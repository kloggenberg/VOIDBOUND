import pygame

from voidbound.core import settings
from voidbound.entities.player import Player
from voidbound.world.room import Room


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
        screen = pygame.display.set_mode(settings.WINDOW_SIZE)
        pygame.display.set_caption(settings.WINDOW_TITLE)
        clock = pygame.time.Clock()
        bounds = screen.get_rect()
        room = Room(settings.MAP_COLUMNS, settings.MAP_ROWS, settings.TILE_SIZE)
        terrain = room.tilemap.render()
        terrain_rect = terrain.get_rect(center=bounds.center)
        player = Player(pygame.Vector2(terrain_rect.topleft) + room.player_spawn)
        marker = pygame.Rect(0, 0, player.size, player.size)

        while True:
            dt = clock.tick(settings.TARGET_FPS) / 1000
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return

            player.update(movement_input(), dt, bounds)
            screen.fill(settings.BACKGROUND_COLOR)
            screen.blit(terrain, terrain_rect)
            marker.center = round(player.position.x), round(player.position.y)
            pygame.draw.rect(screen, settings.PLAYER_COLOR, marker)
            pygame.display.flip()
    finally:
        pygame.quit()
