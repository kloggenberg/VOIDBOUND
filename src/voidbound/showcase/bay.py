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
from voidbound.showcase.projection import (
    DECK,
    PROJECTION,
    aim_target,
    project,
    steering,
)
from voidbound.showcase.view import BayView, draw_reticle
from voidbound.systems.dash import SPEED

ASSETS = Path(__file__).parent


def _pointer(display: Display) -> pygame.Vector2 | None:
    """Read the pointer once per frame, ignoring borders and lost focus."""
    pointer = (
        display.window_to_canvas(pygame.mouse.get_pos())
        if pygame.mouse.get_focused()
        else None
    )
    return pointer


def dash_heading(
    player: Player,
    keys: pygame.Vector2,
    pointer: pygame.Vector2 | None,
    viewport: pygame.Rect,
) -> pygame.Vector2:
    """Prefer movement, then the current cursor, then the last valid aim."""
    if keys.length_squared():
        return keys.copy()
    feet = project(player.position)
    if pointer is not None:
        delta = pointer + pygame.Vector2(viewport.topleft) - feet
        if delta.length_squared() > 1e-8:
            return delta
    # Symmetric samples cancel the bilinear deck's curvature term, leaving
    # the projected heading at the player's feet.
    half_step = player.aim_dir * 0.5
    return project(player.position + half_step) - project(player.position - half_step)


def step_player(
    player: Player,
    character: CharacterSprite,
    keys: pygame.Vector2,
    sprinting: bool,
    request: pygame.Vector2 | None,
) -> None:
    """Resolve one fixed tick of deck movement and record actual dash travel."""
    player.dash.advance(request if player.health else None)
    if player.dash.active:
        velocity = PROJECTION.steering(
            player.dash.direction, player.position, FIXED_DT, SPEED
        )
    else:
        velocity = steering(keys, player.position, FIXED_DT, sprinting=sprinting)
    player.speed = velocity.length()
    before = project(player.position)
    player.update(velocity, FIXED_DT, DECK)
    delta = project(player.position) - before
    character.gait.advance(delta, sprinting or player.dash.active)
    character.advance_trail(
        before if player.dash.active and delta.length_squared() > 1e-8 else None
    )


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
        pending_dash = None
        while True:
            elapsed = clock.tick(settings.TARGET_FPS)
            pressed = False
            for event in pygame.event.get():
                display.handle_event(event)
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    pressed = True
                if event.type == pygame.QUIT or (
                    event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
                ):
                    return
            keys = movement_input()
            sprinting = bool(pygame.key.get_mods() & pygame.KMOD_SHIFT)
            pointer = _pointer(display)
            if pressed and pending_dash is None:
                pending_dash = dash_heading(player, keys, pointer, view.camera.viewport)
            for _ in range(simulation.advance(elapsed)):
                step_player(player, character, keys, sprinting, pending_dash)
                pending_dash = None
            view.draw(player.position, elapsed / 1000, character)
            pygame.mouse.set_visible(pointer is None)
            if pointer is not None:
                player.aim_at(aim_target(pointer, view.camera.viewport))
                draw_reticle(display.canvas, pointer)
            display.present()
    finally:
        pygame.quit()
