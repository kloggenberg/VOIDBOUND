"""Fixed simulation ticks driven by Pygame's millisecond frame clock."""

SIMULATION_HZ = 60
FIXED_DT = 1 / SIMULATION_HZ
MAX_TICKS_PER_FRAME = 5


class FixedStepClock:
    def __init__(self) -> None:
        self._remainder = 0

    def advance(self, elapsed_ms: int) -> int:
        """Return ticks due, retaining fractional time but dropping excess backlog."""
        # Count thousandths of a tick to avoid rounding 1/60 s to 16 or 17 ms.
        total = self._remainder + elapsed_ms * SIMULATION_HZ
        ticks, self._remainder = divmod(total, 1000)
        return min(ticks, MAX_TICKS_PER_FRAME)
