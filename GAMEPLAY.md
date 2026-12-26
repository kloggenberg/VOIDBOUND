# VOIDBOUND gameplay design

Sector 03 is the first combat playground. Today the scavenger can aim, walk, sprint and
dash around the painted bay. This document describes planned gameplay.
See the [README](README.md) for current controls.
Use the [combat concept sheet and art guide](COMBAT_ART_DIRECTION.md)
when designing weapon poses, enemy warnings and hit effects.

## The first fight

Move sideways while aiming at an approaching enemy. Dash into reach, land
a cleaver swing, then back away while keeping the reticle on the target.
Spend the charge from melee hits to fire a rivet. When charge runs out,
close the distance again or reposition for a safer opening.

The player always has a usable melee attack. Landing it creates a choice
between spending charge immediately and saving a shot for a dangerous target.
Swinging at empty space earns nothing.

## Controls and movement

| Input | Intended action | Status |
| --- | --- | --- |
| WASD or arrows | Move in eight screen-relative directions | Playable |
| Hold either Shift | Sprint at 1.6 times walking speed | Playable |
| Mouse | Aim independently of movement using a subtle reticle | Playable |
| Space | Dash along movement, or towards aim while stationary | Playable |
| Left click | Sweep the melee weapon towards the cursor | Proposed binding |
| Right click | Fire one ranged shot per press | Proposed binding |

Keep diagonal speed consistent. A player moving left can attack right.
Use actual travel for the stride and mouse aim for the weapon. The current
artwork uses full-body poses. A reticle can establish independent aim first.
Showing the torso and legs facing different directions may need layered art.

Press Space once to lock the dash direction. With no movement input, use
the reticle or the last valid aim if the cursor is outside the canvas.
The dash stops at deck boundaries and leaves fading cyan silhouettes.

Initial tuning at 60 Hz gives 150 projected pixels over nine ticks, damage
protection for the first six ticks and 45 ticks between launches. Holding
Space does not repeat a dash. Shift keeps its usual sprint behaviour.

## Starter pair

The [weapon definitions](src/voidbound/systems/weapons.py) give each player
both weapons. The Cleaver recovers in 0.35 seconds and the Rivet Gun in
0.60 seconds. These initial timings are independent and subject to playtesting.
Attacks, damage and charge transfer are planned for later branches.

| Weapon | Attack | Resource |
| --- | --- | --- |
| Coolant Cleaver | Fast directional sweep with a small forward step and knockback | No ammo cost. Confirmed hits restore ranged charge. |
| Rivet Gun | High-impact, semi-automatic bolt along the aim direction | Each shot spends charge. Insufficient charge prevents firing. |

Show health, charge and dash readiness during the fight. Try a brief white
flash on the target, a short impact pause and subtle camera shake on solid
hits. Check that these cues leave the reticle and incoming attacks readable.

## Hybrid weapon progression

1. **Choose a starting pair.** Begin with the cleaver and rivet gun available.
   Every run starts with both a melee and a ranged option.
2. **Adapt during the run.** Discover replacement weapons and modifiers.
   A hydraulic hammer could replace the cleaver while the player keeps the
   rivet gun. Different pairings should still reward successful melee hits.
3. **Expand future choices.** The persistent town will unlock additional
   starting equipment. Finding a weapon in a dungeon and unlocking it as a
   starting option are separate events.

The first combat milestone needs only the starter pair and targets in the
existing bay. Test replacements and modifiers once the basic loop feels good.
Town progression belongs to a later phase.

## Playtest questions

- Can a player circle a target and keep aiming at it while the camera moves?
- Does a stationary dash follow aim, and does a moving dash follow movement?
- Can the player tell when a hit earns charge and when the next shot is ready?
- Does closing to melee range feel worth the risk once enemies fight back?

## Open decisions

Leave death penalties, resource retention and extraction for a later design
discussion. Inventory management, rarity, the town economy and balance values
also remain open. Playtest starting charge, charge per hit, multi-target hits,
shot cost, damage and timings before fixing numbers.
