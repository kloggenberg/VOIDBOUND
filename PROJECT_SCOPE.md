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
3. Aim while moving, dash into reach and land melee hits to charge ranged shots.
4. On death, review the game-over screen and start a fresh run.

During development, **R** rebuilds the layout in place. Regeneration preserves
player health and run progress. Starting a new run resets temporary progress.
See [gameplay design](GAMEPLAY.md) for the starter weapons, discoveries
during runs and future town unlocks. Death penalties and extraction remain open.

## Art direction

Follow the [combat art direction](COMBAT_ART_DIRECTION.md) for weapons,
enemies and attack effects.

Use the [Sector 03 walkthrough](README.md#industrial-showcase) as the visual
reference. Look down across a diamond-shaped deck with both grid axes running
diagonally on screen. Build the floor from reusable slabs, grates and edge
pieces so a generated sector can share the character of the painted bay.

The scavenger should look small beside a turbine yet remain easy to follow.
Keep the orange helmet, cyan visor, red scarf and backpack legible from all
eight directions. Frame warm pools of light with teal growth, coral fronds
and cool blue shafts.

- Draw wall fronts two to three tiles tall. Expose structural ribs, pipes,
  caution stripes, vents and leaking grates on the surfaces facing the player.
- Sort actors and tall structures by the projected depth of their footprints. Fade a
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

Use detailed pixel art with clear silhouettes and animated sprite sheets.
Match the showcase at a reference canvas of 1280 x 720. Check readability
in windowed and fullscreen play as the main renderer migrates.

## Phase 1 acceptance criteria

- The game supports `MENU`, `PLAYING` and `GAME_OVER`, including restart.
- Simulation runs at a fixed 60 Hz. Target 60 FPS on typical desktop hardware.
- WASD and arrows move relative to the screen at consistent speed across
  eight headings. Hold either Shift key to sprint at 1.6 times walking speed.
  Match the stride to actual travel and stop it when fully blocked.
- Mouse aim controls attacks independently of travel. Confirmed melee
  hits restore charge for ranged shots. Show health, charge and dash readiness.
- Axis-separated collision
  prevents entering solids. Dash respects walls, has a cooldown and grants
  brief invulnerability.
- The camera follows smoothly, stays inside world bounds and keeps the
  same field of view across window sizes. Preserve the canvas aspect ratio.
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
