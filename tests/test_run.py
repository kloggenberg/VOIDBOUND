"""Check which state survives room visits and layout replacement."""

import pygame
import pytest

from voidbound.progression.run import Run
from voidbound.world.room import Room
from voidbound.world.world import RoomState, World, build_world


def test_revisiting_preserves_player_and_enemy_state() -> None:
    """Retain damage to both the player and local enemies across a round trip."""
    world = build_world(40, 24, 32)
    run = Run(world)
    arena = world.current
    run.player.take_damage(10)
    arena.enemies[0].take_damage(5)
    run.enter_room("chamber")
    assert world.current.enemies == []
    assert world.current.room.tilemap is not arena.room.tilemap
    assert len(world.current.walls) < len(arena.walls)
    run.enter_room("arena")
    assert world.current is arena
    assert run.player.health == 90
    assert world.current.enemies[0].health == 45


def test_destination_determines_spawn_and_bounds() -> None:
    """Use the destination geometry when moving between unequal rooms."""
    first = RoomState(Room(12, 8, 32), [])
    second = RoomState(Room(8, 6, 32), [])
    world = World({"first": first, "second": second}, start="first")
    run = Run(world)
    run.enter_room("second")
    assert run.player.position == second.room.player_spawn
    assert world.current.bounds == pygame.Rect(0, 0, 256, 192)


def test_unknown_room_leaves_world_unchanged() -> None:
    """Keep the original location when a destination lookup fails."""
    world = build_world(40, 24, 32)
    run = Run(world)
    before = run.player.position.copy()
    with pytest.raises(KeyError):
        run.enter_room("missing")
    assert world.current is world.rooms["arena"]
    assert run.player.position == before


def test_replacing_world_preserves_player_and_health() -> None:
    """Transfer the same injured character to the new spawn."""
    run = Run(build_world(40, 24, 32))
    player = run.player
    player.take_damage(10)
    replacement = World({"entry": RoomState(Room(8, 6, 32), [])}, start="entry")
    run.replace_world(replacement)
    assert run.world is replacement
    assert run.player is player
    assert player.health == 90
    assert player.position == replacement.current.room.player_spawn


def test_only_new_run_creates_a_fresh_player() -> None:
    """Preserve death across map changes and restore health on a new attempt."""
    old = Run(build_world(40, 24, 32))
    old.player.take_damage(old.player.max_health)
    old.replace_world(build_world(40, 24, 32))
    assert old.player.health == 0

    fresh = Run(build_world(40, 24, 32))
    assert fresh.player is not old.player
    assert fresh.player.health == fresh.player.max_health
    assert fresh.player.position == fresh.world.current.room.player_spawn
