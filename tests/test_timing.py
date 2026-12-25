"""Check the conversion of elapsed milliseconds to simulation ticks."""

import pytest

from voidbound.core.timing import MAX_TICKS_PER_FRAME, FixedStepClock


@pytest.mark.parametrize(
    "frames", [[10] * 100, [20] * 50, [16, 17, 17] * 20, [50] * 20]
)
def test_one_second_produces_sixty_ticks(frames: list[int]) -> None:
    """Require identical tick totals across different frame schedules."""
    clock = FixedStepClock()
    assert sum(clock.advance(ms) for ms in frames) == 60


def test_fractional_ticks_carry_between_frames() -> None:
    """Carry partial time across a frame with no elapsed milliseconds."""
    clock = FixedStepClock()
    assert clock.advance(16) == 0
    assert clock.advance(0) == 0
    assert clock.advance(1) == 1
    assert clock.advance(33) == 2


def test_stall_drops_excess_ticks_but_preserves_fraction() -> None:
    """Bound catch-up work without losing the sub-tick remainder."""
    clock = FixedStepClock()
    assert clock.advance(1016) == MAX_TICKS_PER_FRAME
    assert clock.advance(0) == 0
    assert clock.advance(1) == 1
