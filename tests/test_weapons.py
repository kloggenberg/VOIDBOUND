"""Check starter weapons, cooldown boundaries and run ownership."""

from dataclasses import replace

import pygame

from voidbound.core.timing import FIXED_DT
from voidbound.entities.player import Player
from voidbound.progression.run import Run
from voidbound.systems.weapons import (
    COOLANT_CLEAVER,
    RIVET_GUN,
    EquippedWeapon,
    Loadout,
)
from voidbound.world.world import build_world


def test_starter_pair_has_independent_cooldowns() -> None:
    """Allow either weapon while the other recovers, even when standing still."""
    player = Player(pygame.Vector2(100, 100))
    bounds = pygame.Rect(0, 0, 200, 200)
    melee, ranged = player.loadout.melee, player.loadout.ranged
    assert melee.spec is COOLANT_CLEAVER
    assert ranged.spec is RIVET_GUN
    assert melee.try_start()
    assert ranged.try_start()
    for tick in range(1, 37):
        player.update(pygame.Vector2(), FIXED_DT, bounds)
        assert melee.ready == (tick >= 21)
        assert ranged.ready == (tick >= 36)
    assert ranged.try_start()


def test_repeated_attack_does_not_extend_custom_cooldown() -> None:
    """Use the equipped definition and ignore early requests."""
    weapon = EquippedWeapon(replace(COOLANT_CLEAVER, cooldown=0.5))
    assert weapon.try_start()
    weapon.advance(0.25)
    assert not weapon.try_start()
    assert weapon.remaining == 0.25
    weapon.advance(1.0)
    assert weapon.remaining == 0
    assert weapon.try_start()


def test_player_timers_are_private_and_reset_on_respawn() -> None:
    """Share definitions without carrying cooldowns between players or lives."""
    player = Player(pygame.Vector2(100, 100))
    assert player.loadout.melee.try_start()
    assert Loadout().melee.ready
    player.respawn(player.position)
    assert player.loadout.melee.ready


def test_weapon_state_survives_room_and_layout_changes() -> None:
    """Keep equipped weapons and their remaining timers with the player."""
    run = Run(build_world(40, 24, 32))
    weapon = run.player.loadout.ranged
    assert weapon.try_start()
    run.enter_room("chamber")
    run.replace_world(build_world(40, 24, 32))
    assert run.player.loadout.ranged is weapon
    assert weapon.remaining == RIVET_GUN.cooldown
