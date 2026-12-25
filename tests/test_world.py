"""Check the initial world configuration."""

from voidbound.world.world import build_world


def test_world_starts_in_existing_arena() -> None:
    """Start in the arena with the expected enemy roster."""
    world = build_world(40, 24, 32)
    assert world.current is world.rooms["arena"]
    assert len(world.current.enemies) == 5
