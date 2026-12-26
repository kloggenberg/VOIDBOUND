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
from voidbound.showcase.projection import DECK, aim_target, project, steering
from voidbound.showcase.view import BayView, draw_reticle

ASSETS = Path(__file__).parent


def _update_aim(display: Display, view: BayView, player: Player) -> None:
    """Aim through the current frame's viewport and replace the system cursor."""
    pointer = (
        display.window_to_canvas(pygame.mouse.get_pos())
        if pygame.mouse.get_focused()
        else None
    )
    pygame.mouse.set_visible(pointer is None)
    if pointer is None:
        return
    target = aim_target(pointer, view.camera.viewport)
    player.aim_at(target)
    draw_reticle(display.canvas, pointer)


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
            _update_aim(display, view, player)
            display.present()
    finally:
        pygame.quit()
