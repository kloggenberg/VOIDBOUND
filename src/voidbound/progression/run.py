import pygame

from voidbound.entities.player import Player
from voidbound.world.world import World


class Run:
    """One attempt, with a player who persists across maps."""

    def __init__(self, world: World) -> None:
        self.world = world
        self.player = Player(pygame.Vector2(world.current.room.player_spawn))

    def enter_room(self, name: str) -> None:
        self.world.current = self.world.rooms[name]
        self._place_player()

    def replace_world(self, world: World) -> None:
        """Enter the replacement layout without healing or reviving the player."""
        self.world = world
        self._place_player()

    def _place_player(self) -> None:
        self.player.position.update(self.world.current.room.player_spawn)
