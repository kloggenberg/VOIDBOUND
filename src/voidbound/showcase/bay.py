"""Run the combat-free industrial bay with the existing fixed-step simulation."""

from pathlib import Path

import pygame

from voidbound.core import settings
from voidbound.core.display import Display
from voidbound.core.game import movement_input
from voidbound.core.timing import FIXED_DT, FixedStepClock
from voidbound.entities.player import Player
from voidbound.rendering.assets import AssetManager
from voidbound.rendering.character import CharacterSprite
from voidbound.showcase.projection import DECK, project, steering
from voidbound.showcase.view import BayView

ASSETS = Path(__file__).parent


def explore() -> None:
    """Walk the projected deck using the normal movement and display controls."""
    pygame.display.init()
    try:
        pygame.font.init()
        display = Display((1280, 720), integer_scale=False)
        pygame.display.set_caption("VOIDBOUND  |  Sector 03  -  Coolant Rib A")
        assets = AssetManager(ASSETS)
        view = BayView(display.canvas, assets)
        character = CharacterSprite.scavenger(assets)
        player = Player(pygame.Vector2(DECK.center), size=36)
        simulation = FixedStepClock()
        clock = pygame.time.Clock()
        while True:
            elapsed = clock.tick(settings.TARGET_FPS)
            for event in pygame.event.get():
                display.handle_event(event)
                if event.type == pygame.QUIT or (
                    event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
                ):
                    return
            keys = movement_input()
            sprinting = bool(pygame.key.get_mods() & pygame.KMOD_SHIFT)
            for _ in range(simulation.advance(elapsed)):
                velocity = steering(
                    keys, player.position, FIXED_DT, sprinting=sprinting
                )
                # Player normalises its input, so pass the magnitude separately.
                player.speed = velocity.length()
                before = project(player.position)
                player.update(velocity, FIXED_DT, DECK)
                character.gait.advance(project(player.position) - before, sprinting)
            view.draw(player.position, elapsed / 1000, character)
            display.present()
    finally:
        pygame.quit()
