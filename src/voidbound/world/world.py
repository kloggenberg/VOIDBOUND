import pygame

from voidbound.entities.enemy import Enemy
from voidbound.entities.player import Player
from voidbound.world.dungeon import build_dungeon
from voidbound.world.room import Room
from voidbound.world.spawning import spawn_enemies


class RoomState:
    """Keep a room's terrain, obstacles and enemies together across visits."""

    def __init__(self, room: Room, enemies: list[Enemy]) -> None:
        self.room = room
        self.enemies = enemies
        self.terrain = room.tilemap.render()
        self.torches = room.tilemap.torch_centers()
        self.bounds = self.terrain.get_rect()
        self.walls = room.tilemap.wall_rects(self.bounds.topleft)


class World:
    def __init__(self, rooms: dict[str, RoomState], start: str) -> None:
        self.rooms = rooms
        self.current = rooms[start]
        self.player = Player(pygame.Vector2(self.current.room.player_spawn))

    def enter_room(self, name: str) -> None:
        """Move to the destination spawn without resetting player health."""
        self.current = self.rooms[name]
        self.player.position.update(self.current.room.player_spawn)


def build_world(columns: int, rows: int, tile_size: int) -> World:
    arena = build_dungeon(columns, rows, tile_size)
    chamber = Room(columns, rows, tile_size)
    return World(
        {
            "arena": RoomState(arena, spawn_enemies(arena)),
            "chamber": RoomState(chamber, []),
        },
        start="arena",
    )
