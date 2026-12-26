"""Define shared weapon tuning and track independent attack cooldowns."""

from dataclasses import dataclass, field
from typing import Generic, TypeVar


@dataclass(frozen=True)
class WeaponSpec:
    """Express cooldown in seconds and knockback distance in world pixels."""

    name: str
    damage: int
    cooldown: float
    knockback: float


@dataclass(frozen=True)
class MeleeSpec(WeaponSpec):
    """Describe a sweep in world pixels and degrees, with charge per hit."""

    reach: float
    arc_degrees: float
    charge_gain: int


@dataclass(frozen=True)
class RangedSpec(WeaponSpec):
    """Describe a shot's speed in world pixels per second and charge cost."""

    projectile_speed: float
    charge_cost: int


COOLANT_CLEAVER = MeleeSpec(
    name="Coolant Cleaver",
    damage=25,
    cooldown=0.35,
    knockback=16,
    reach=72,
    arc_degrees=120,
    charge_gain=15,
)
RIVET_GUN = RangedSpec(
    name="Rivet Gun",
    damage=60,
    cooldown=0.6,
    knockback=32,
    projectile_speed=850,
    charge_cost=30,
)

Spec = TypeVar("Spec", bound=WeaponSpec)


@dataclass
class EquippedWeapon(Generic[Spec]):
    """Keep one equipped weapon's timer separate from its shared definition."""

    spec: Spec
    remaining: float = field(default=0.0, init=False)

    @property
    def ready(self) -> bool:
        """Report whether the cooldown has elapsed."""
        return self.remaining == 0.0

    def try_start(self) -> bool:
        """Start a ready attack without extending an existing cooldown."""
        if not self.ready:
            return False
        self.remaining = self.spec.cooldown
        return True

    def advance(self, dt: float) -> None:
        """Consume simulation time and discard rounding residue at tick boundaries."""
        self.remaining -= max(0.0, dt)
        if self.remaining < 1e-9:
            self.remaining = 0.0


@dataclass
class Loadout:
    """Give each player a fresh pair of independently timed weapons."""

    melee: EquippedWeapon[MeleeSpec] = field(
        default_factory=lambda: EquippedWeapon(COOLANT_CLEAVER)
    )
    ranged: EquippedWeapon[RangedSpec] = field(
        default_factory=lambda: EquippedWeapon(RIVET_GUN)
    )

    def advance(self, dt: float) -> None:
        """Advance both slots even when the player is idle."""
        self.melee.advance(dt)
        self.ranged.advance(dt)
