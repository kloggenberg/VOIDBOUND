"""Group persistent room data and construct the starting world."""

from voidbound.entities.enemy import Enemy
from voidbound.world.dungeon import build_dungeon
from voidbound.world.room import Room
from voidbound.world.spawning import spawn_enemies


class RoomState:
    """Keep enemies and collision geometry available between visits.

    Attributes:
        room: Completed layout and spawn information.
        enemies: Mutable roster retained while other rooms are active.
        bounds: Outer room rectangle in world pixels.
        walls: Solid hitboxes captured from the initial layout.
    """

    def __init__(self, room: Room, enemies: list[Enemy]) -> None:
        """Capture collision geometry after placing all obstacles.

        Args:
            room: Completed room layout.
            enemies: Initial occupants of this room.
        """
        self.room = room
        self.enemies = enemies
        self.bounds = room.tilemap.bounds
        self.walls = room.tilemap.wall_rects(self.bounds.topleft)


class World:
    """Track the active location within a collection of named rooms.

    Attributes:
        rooms: Room states keyed by their travel destinations.
        current: Active room used for simulation and rendering.
    """

    def __init__(self, rooms: dict[str, RoomState], start: str) -> None:
        """Select the initial room without constructing a player.

        Args:
            rooms: Available locations and their state.
            start: Key of the first active room.

        Raises:
            KeyError: The starting location is absent from rooms.
        """
        self.rooms = rooms
        self.current = rooms[start]


def build_world(columns: int, rows: int, tile_size: int) -> World:
    """Create the occupied arena and a separate empty chamber.

    Args:
        columns: Width in tiles.
        rows: Height in tiles.
        tile_size: Positive side length of each tile in pixels.

    Returns:
        A fresh world with the arena selected.

    Raises:
        ValueError: The arena dimensions or enemy spawn positions are invalid.
    """
    arena = build_dungeon(columns, rows, tile_size)
    chamber = Room(columns, rows, tile_size)
    return World(
        {
            "arena": RoomState(arena, spawn_enemies(arena)),
            "chamber": RoomState(chamber, []),
        },
        start="arena",
    )
