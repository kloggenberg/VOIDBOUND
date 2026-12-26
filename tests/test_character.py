"""Check character animation independently of the bay and camera."""

import pygame

from voidbound.rendering.character import CharacterSprite, Gait


def test_walk_sprint_and_idle_share_facing() -> None:
    """Keep the stride phase across pace changes and stop at a blocked edge."""
    gait = Gait()
    gait.advance(pygame.Vector2(-24, 0), False)
    assert gait.phase == 1
    assert not gait.sprinting
    gait.advance(pygame.Vector2(-30, 0), True)
    assert gait.sprinting
    assert gait.phase == 2
    gait.advance(pygame.Vector2(-24, 0), False)
    assert not gait.sprinting
    assert gait.phase == 3
    gait.advance(pygame.Vector2(), True)
    assert not gait.sprinting
    assert gait.facing == 4
    assert gait.phase == 0


def test_sprint_cycle_wraps_at_one_full_stride() -> None:
    """A full diagonal stride uses the same distance as a horizontal one."""
    gait = Gait()
    gait.advance(pygame.Vector2(72, 96), True)
    assert gait.phase == 0
    assert gait.sprinting
    assert gait.facing == 1


def test_character_draw_uses_feet_and_preserves_stride() -> None:
    """Select the right pose across pace changes without advancing on draw."""
    canvas = pygame.Surface((120, 120))
    walk = pygame.Surface((10, 40))
    walk.fill("blue")
    sprint = pygame.Surface((12, 36))
    sprint.fill("red")
    character = CharacterSprite({(0, 1): walk, (0, 0): walk}, {(0, 2): sprint})
    feet = (60, 70)
    character.gait.advance(pygame.Vector2(24, 0), False)
    character.draw(canvas, feet)
    assert canvas.get_at((55, 35)) == pygame.Color("blue")
    assert canvas.get_at((60, 74)) == pygame.Color("blue")
    assert canvas.get_at((60, 75)) != pygame.Color("blue")
    character.gait.advance(pygame.Vector2(30, 0), True)
    character.draw(canvas, feet)
    assert canvas.get_at(feet) == pygame.Color("red")
    assert character.gait.phase == 2
    character.gait.advance(pygame.Vector2(), True)
    character.draw(canvas, feet)
    assert canvas.get_at(feet) == pygame.Color("blue")
