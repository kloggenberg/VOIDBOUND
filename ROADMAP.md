# VOIDBOUND roadmap

The four milestones below belong to **Phase 1**, the standalone dungeon
crawler. The persistent town belongs to a later phase. Branches describe
the proposed order of work and do not imply that a feature has shipped.

## Existing foundation

The prototype has a resizable display, camera, static arena, wall collision,
enemy pursuit and attacks, health HUD, room management, decorative tiles
and dynamic lighting. See the [README](README.md) for current controls.

## A. Project foundations

| Order | Branch | Deliverable |
| --- | --- | --- |
| 01 | `docs/project-vision` | Scope, architecture, roadmap and working conventions |
| 02 | `refactor/run-state` | Run owns the player independently of the map |
| 03 | `refactor/game-loop` | Fixed 60 Hz simulation with frame-independent rendering |
| 04 | `refactor/rendering-system` | Separate drawing and terrain caches from gameplay data |

**Checkpoint**

The existing arena still plays the same. Replacing the map
preserves the player, health and run state.

## B. Handcrafted industrial sector

| Order | Branch | Deliverable |
| --- | --- | --- |
| 05 | `feat/industrial-tileset` | Concrete, rust, moss and industrial floor surfaces |
| 06 | `feat/oblique-rendering` | Tall south-facing walls anchored to grid footprints |
| 07 | `feat/y-sorting` | Actors pass behind structures with obstruction fading |
| 08 | `feat/industrial-decoration` | Pipes, vents, guardrails, markings and oversized machinery |
| 09 | `feat/atmospheric-lighting` | Adapt existing lighting to hazard beacons and vents |
| 10 | `feat/parallax-depth` | Visible shaft layers beneath grates and catwalks |
| 11 | `feat/environmental-effects` | Drifting dust, steam and sparks |

**Checkpoint**

Walk from a narrow passage into a large bay, pass behind
a pillar and cross a shaft. Review scale, visibility and frame times.
Compare 640×360 and 480×270 before settling the art resolution.

## C. Procedural world

| Order | Branch | Deliverable |
| --- | --- | --- |
| 12 | `feat/sector-system` | Sector identity, boundaries and names |
| 13 | `feat/room-types` | Maintenance rooms, industrial bays and utility chambers |
| 14 | `feat/procedural-generation` | Reproducible room layouts and spawn placement |
| 15 | `feat/catwalk-system` | Traversable connections between rooms |
| 16 | `feat/world-validation` | Reachability, safe spawns and bounded generation retries |
| 17 | `feat/dungeon-regeneration` | R regenerates the dungeon while preserving the run |

**Checkpoint**

Reproduce a sector from its seed, reach every required
room and regenerate safely without losing health or progress.

## D. Playable run

| Order | Branch | Deliverable |
| --- | --- | --- |
| 18 | `feat/game-states` | Menu, playing and game-over transitions |
| 19 | `feat/smooth-camera` | Smooth tracking with clamped edges |
| 20 | `feat/player-dash` | Collision-aware dash, cooldown and invulnerability |
| 21 | `feat/player-combat` | Melee attacks and enemy damage |
| 22 | `feat/telemetry-hud` | Sector label and redesigned player HUD |
| 23 | `feat/death-respawn` | Death handling and fresh runs |

**Checkpoint**

Start from the menu, explore, fight, die and restart.
Confirm that a fresh run resets temporary progress. Review the full
[Phase 1 criteria](PROJECT_SCOPE.md) before expanding scope.

## Beyond Phase 1

Plan equipment, loot, bosses, permanent progression and distribution
separately. A later persistent settlement can use the profile boundary
for trading and AI-driven NPCs. See [architecture](ARCHITECTURE.md).
