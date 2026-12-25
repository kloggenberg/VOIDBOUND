import pygame
import pytest

from voidbound.world.room import Room
from voidbound.world.world import RoomState, World, build_world


def test_world_starts_in_existing_arena() -> None:
    world = build_world(40, 24, 32)
    assert world.current is world.rooms["arena"]
    assert world.player.position == world.current.room.player_spawn
    assert len(world.current.enemies) == 5


def test_revisiting_preserves_player_and_enemy_state() -> None:
    world = build_world(40, 24, 32)
    arena = world.current
    world.player.take_damage(10)
    arena.enemies[0].take_damage(5)
    world.enter_room("chamber")
    assert world.current.enemies == []
    assert world.current.terrain is not arena.terrain
    assert len(world.current.walls) < len(arena.walls)
    world.enter_room("arena")
    assert world.current is arena
    assert world.player.health == 90
    assert world.current.enemies[0].health == 45


def test_destination_determines_spawn_and_bounds() -> None:
    first = RoomState(Room(12, 8, 32), [])
    second = RoomState(Room(8, 6, 32), [])
    world = World({"first": first, "second": second}, start="first")
    world.enter_room("second")
    assert world.player.position == second.room.player_spawn
    assert world.current.bounds == pygame.Rect(0, 0, 256, 192)


def test_unknown_room_leaves_world_unchanged() -> None:
    world = build_world(40, 24, 32)
    with pytest.raises(KeyError):
        world.enter_room("missing")
    assert world.current is world.rooms["arena"]
