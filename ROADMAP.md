# VOIDBOUND roadmap

The four milestones below belong to **Phase 1**, the standalone dungeon
crawler. The persistent town belongs to a later phase. Branches describe
the proposed order of work and do not imply that a feature has shipped.

## Existing foundation

The prototype has a resizable display, camera, static arena, wall collision,
enemy pursuit and attacks, health HUD, room management, decorative tiles
and dynamic lighting. See the [README](README.md) for current controls.

The separate [Sector 03 showcase](README.md#industrial-showcase) establishes
the projected view, eight-direction animation, sprint and camera feel.
Keep it playable as a reference while migrating the main game. The existing
run state, fixed-step loop and renderer form the starting point.

## A. Bring showcase movement into gameplay

| Order | Branch | Deliverable |
| --- | --- | --- |
| 01 | `docs/updated-project-vision` | Record the approved direction and migration plan |
| 02 | `refactor/projection-system` | Reusable grid projection and inverse screen-relative steering |
| 03 | `refactor/character-system` | Scavenger facing, walk and Shift sprint with world collision |
| 04 | `refactor/camera-system` | Smooth tracking and clamping in projected coordinates |
| 05 | `feat/asset-manager` | Shared loading and caching for sprites and modular artwork |

**Checkpoint**

Compare all eight headings against the showcase. Walk and sprint along
walls, stop against a corner and toggle fullscreen near the room edge.
Check that enemy pursuit, damage and the health HUD still work.

## B. Build a modular industrial sector

| Order | Branch | Deliverable |
| --- | --- | --- |
| 06 | `feat/industrial-floor-tiles` | Concrete slabs, metal panels, grates and hazard markings |
| 07 | `feat/industrial-walls` | Tall wall segments anchored to solid footprints |
| 08 | `feat/depth-sorting` | Projected draw order and obstruction fading |
| 09 | `feat/industrial-props` | Pipes, guardrails, crates and oversized turbines |
| 10 | `feat/vegetation-system` | Teal moss, hanging vines and coral growth |
| 11 | `feat/environmental-lighting` | Warm hazard lamps, glowing vents and player light |
| 12 | `feat/environmental-effects` | Drifting dust, steam and sparks |
| 13 | `feat/parallax-depth` | Distant shafts beneath grates and catwalks |

**Checkpoint**

Walk from a narrow passage into a bay assembled from reusable pieces.
Pass behind a pillar and cross a shaft. Compare scale, visibility and
frame times with the showcase before generating more rooms.

## C. Procedural world

| Order | Branch | Deliverable |
| --- | --- | --- |
| 14 | `feat/sector-system` | Sector identity, boundaries and names |
| 15 | `feat/room-generation` | Maintenance rooms, industrial bays and utility chambers |
| 16 | `feat/corridor-system` | Walkable corridors and catwalks |
| 17 | `feat/door-system` | Doorways and room transitions |
| 18 | `feat/dungeon-generation` | Seeded room connections and spawn placement |
| 19 | `feat/world-validation` | Reachability, safe spawns and bounded retries |
| 20 | `feat/dungeon-regeneration` | R rebuilds the layout while preserving the run |

**Checkpoint**

Reproduce a sector from its seed, reach every required
room and regenerate safely without losing health or progress.

## D. Playable run

| Order | Branch | Deliverable |
| --- | --- | --- |
| 21 | `feat/game-states` | Menu, playing and game-over transitions |
| 22 | `feat/player-dash` | Collision-aware dash, cooldown and invulnerability |
| 23 | `feat/player-combat` | Melee attacks and enemy damage |
| 24 | `feat/telemetry-hud` | Sector label and redesigned player HUD |
| 25 | `feat/death-respawn` | Death handling and fresh runs |

**Checkpoint**

Start from the menu, explore, fight, die and restart.
Confirm that a fresh run resets temporary progress. Review the full
[Phase 1 criteria](PROJECT_SCOPE.md) before expanding scope.

## Beyond Phase 1

Plan ranged combat, industrial enemy variants, weapons, inventory, loot,
bosses, permanent progression and distribution
separately. A later persistent settlement can use the profile boundary
for trading and AI-driven NPCs. See [architecture](ARCHITECTURE.md).
