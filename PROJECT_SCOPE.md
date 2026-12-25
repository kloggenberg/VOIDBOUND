# VOIDBOUND project scope

## The experience

A lone scavenger enters a failing industrial city built on a scale too large
to see in one run. A narrow service passage opens into a coolant bay. A
guardrail barely reaches the scavenger's waist, while a conduit fills the
width of the screen. Through a grate, distant beacons blink far below.

Phase 1 is a single-player, real-time roguelike dungeon crawler for Windows
PC, developed in Python and Pygame. The [README](README.md) describes what
is playable now. The following sections describe the target.

## A run

1. Start from the menu and enter a connected, seeded dungeon.
2. Read the sector name, find a route through the machinery and explore.
3. Evade enemies, dash across openings and fight at close range.
4. On death, review the game-over screen and start a fresh run.

During development, **R** rebuilds the layout in place. Regeneration preserves
player health and run progress. Starting a new run resets temporary progress.
These operations must remain distinct as equipment and upgrades arrive.

## Art direction

Use a 3/4 top-down oblique view. Keep the square grid aligned with the
screen axes. Show height through visible south-facing walls, silhouettes and
overlap. Avoid diamond-shaped isometric tiles and flat overhead wall blocks.

- Draw wall fronts two to three tiles tall. Expose structural ribs, pipes,
  caution stripes, vents and leaking grates on the surfaces facing the player.
- Sort actors and tall structures by the bottom of their footprints. Fade a
  foreground obstruction while it hides the scavenger.
- Contrast narrow maintenance corridors with open bays. Place tiny crates,
  guardrails and landing markings near oversized beams and machinery.
- Reveal a slower-moving layer through grates and shaft openings. Use distant
  blinking lights and drifting dust to convey depth.
- Keep silhouettes readable under subtle ambient darkness. Use warm flicker
  around hazard beacons and vents and a soft pool of light around the player.

### Working palette

| Material or signal | Starting colour | Use |
| --- | --- | --- |
| Sun-bleached concrete | `#C9BEA3` | Exposed faces and worn edges |
| Rusted ochre | `#B56832` | Pipe joints and weathered machinery |
| Deep slate | `#253746` | Recesses and floor shadows |
| Overgrown teal | `#259C89` | Moss around leaks and seams |
| Hazard orange | `#FF8A24` | Beacons and hot vents |
| Electric coral | `#FF526A` | Threats and damage feedback |
| Electric cyan | `#39E5EF` | Controls and telemetry |
| Abyss blue | `#101C29` | Distant shaft interiors |

Aim for a colourful 32-bit pixel-art look. Start with runtime-generated
artwork and replace individual assets with sprite sheets as they become
available. Keep 640×360 as the initial internal resolution. Compare 480×270
during the first sector review before changing that default.

## Phase 1 acceptance criteria

- The game supports `MENU`, `PLAYING` and `GAME_OVER`, including restart.
- Simulation runs at a fixed 60 Hz. Target 60 FPS on typical desktop hardware.
- WASD and arrow keys move in eight directions. Axis-separated collision
  prevents entering solids. Dash respects walls, has a cooldown and grants
  brief invulnerability.
- The camera follows smoothly, stays inside world bounds and keeps the
  same field of view across window sizes. Pixel art scales in integer steps.
- Each generated layout has varied rooms, at least one large bay, catwalk
  connections and safe spawns. All required areas are reachable.
- A seed reproduces the layout and spawn placement. R requests a fresh
  layout without restarting the process.
- A sector label such as `SECTOR 01 // COOLANT RIB A` accompanies health
  telemetry. Lighting and occlusion preserve player visibility.
- The player can fight, take damage, die and start another run.

## Later phases

Permanent unlocks, an AI-driven town, NPC routines, trade and an economy
belong outside the dungeon lifecycle. Expanded weapons, loot, bosses and
standalone Windows distribution remain longer-term goals. Multiplayer,
cloud services and mobile support are outside the current scope.

See the [roadmap](ROADMAP.md) for delivery order.
