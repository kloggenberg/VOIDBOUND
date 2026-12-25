"""Manage the player across room visits and replacement dungeon layouts."""

import pygame

from voidbound.entities.player import Player
from voidbound.world.world import World


class Run:
    """Own the player and current world for a single attempt.

    Attributes:
        player: Character whose health and timers survive layout changes.
        world: Current collection of rooms and their local state.
    """

    def __init__(self, world: World) -> None:
        """Create a fresh player at the active room spawn.

        Args:
            world: Initial dungeon for this attempt.
        """
        self.world = world
        self.player = Player(pygame.Vector2(world.current.room.player_spawn))

    def enter_room(self, name: str) -> None:
        """Select a room and move the existing player to its spawn.

        Args:
            name: Key in the current world room dictionary.

        Raises:
            KeyError: The room is unknown. The current location stays unchanged.
        """
        self.world.current = self.world.rooms[name]
        self._place_player()

    def replace_world(self, world: World) -> None:
        """Switch layouts while preserving the player, health and timers.

        Args:
            world: Prepared layout whose active room supplies the new spawn.
        """
        self.world = world
        self._place_player()

    def _place_player(self) -> None:
        """Update position in place without invoking the full respawn reset."""
        self.player.position.update(self.world.current.room.player_spawn)
