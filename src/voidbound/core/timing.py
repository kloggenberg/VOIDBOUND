"""Fixed simulation ticks driven by Pygame's millisecond frame clock."""

# Updates per simulated second and the corresponding tick duration in seconds.
SIMULATION_HZ = 60
FIXED_DT = 1 / SIMULATION_HZ
# Bound catch-up work so a long stall cannot monopolise the next frame.
MAX_TICKS_PER_FRAME = 5


class FixedStepClock:
    """Convert elapsed milliseconds to whole simulation ticks without drift."""

    def __init__(self) -> None:
        """Start with no partial tick carried over from a previous frame."""
        self._remainder = 0

    def advance(self, elapsed_ms: int) -> int:
        """Accumulate elapsed time and bound the work for one frame.

        Args:
            elapsed_ms: Non-negative milliseconds since the previous frame.

        Returns:
            Number of fixed updates to run. Excess whole ticks are dropped after a
            stall, while fractional time carries into the next frame.
        """
        # Count thousandths of a tick to avoid rounding 1/60 s to 16 or 17 ms.
        total = self._remainder + elapsed_ms * SIMULATION_HZ
        ticks, self._remainder = divmod(total, 1000)
        return min(ticks, MAX_TICKS_PER_FRAME)
