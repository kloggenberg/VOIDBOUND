# VOIDBOUND roadmap

The five milestones below belong to **Phase 1**, the standalone dungeon
crawler. The persistent town belongs to a later phase. Branches describe
the proposed order of work and do not imply that a feature has shipped.

## Existing foundation

Sector 03 is the default game. Build on its projected deck, animated
scavenger, sprint, smooth camera, lighting and fullscreen presentation.
The original arena remains accessible through `--arena` for checking
collision, enemy pursuit, attacks, health and room management.

## A. Extract reusable systems from Sector 03

| Order | Branch | Deliverable |
| --- | --- | --- |
| 01 | `refactor/showcase-foundation` | Launch Sector 03 by default and retain arena access |
| 02 | `refactor/character-system` | Extract the existing scavenger, facing and walk and sprint animations |
| 03 | `refactor/projection-system` | Generalise the deck projection and inverse steering |
| 04 | `refactor/camera-system` | Extract smooth tracking and clamping |
| 05 | `feat/asset-manager` | Shared loading and caching for sprites and modular artwork |

**Checkpoint**

Walk and sprint in all eight directions. Stop against the platform edges
and toggle fullscreen. Check that animation, camera framing, lighting and
movement still match the approved bay.

## B. Test combat in Sector 03

Use the existing painted deck for the [first fight](GAMEPLAY.md).
Keep the starter pair in focus before adding loot or town systems.

| Order | Branch | Deliverable |
| --- | --- | --- |
| 06 | `feat/mouse-aiming` | Independent mouse aim and reticle across window sizes |
| 07 | `feat/player-dash` | Movement or aim direction, cooldown, invulnerability and trail |
| 08 | `feat/weapon-system` | Data-driven starter pair and attack cooldowns |
| 09 | `feat/melee-combat` | Coolant Cleaver sweep, forward motion and knockback |
| 10 | `feat/combat-targets` | Training targets for testing hits and misses |
| 11 | `feat/ranged-combat` | Semi-automatic Rivet Gun and bolt collision |
| 12 | `feat/weapon-charge` | Melee hits replenish charge spent on shots |
| 13 | `feat/combat-feedback` | Hit pause, target flash and subtle camera shake |
| 14 | `feat/combat-hud` | Health, weapon charge and dash cooldown |
| 15 | `feat/industrial-enemies` | An enemy encounter on the existing deck |

**Checkpoint**

Strafe while aiming, dash into melee range, earn charge and fire a bolt.
Check misses, empty charge, blocked movement and incoming damage. Playtest
the encounter before moving on to modular artwork.

## C. Build a modular industrial sector

| Order | Branch | Deliverable |
| --- | --- | --- |
| 16 | `feat/industrial-floor-tiles` | Concrete slabs, metal panels, grates and hazard markings |
| 17 | `feat/industrial-walls` | Tall wall segments anchored to solid footprints |
| 18 | `feat/depth-sorting` | Projected draw order and obstruction fading |
| 19 | `feat/industrial-props` | Pipes, guardrails, crates and oversized turbines |
| 20 | `feat/vegetation-system` | Teal moss, hanging vines and coral growth |
| 21 | `feat/environmental-lighting` | Warm hazard lamps, glowing vents and player light |
| 22 | `feat/environmental-effects` | Drifting dust, steam and sparks |
| 23 | `feat/parallax-depth` | Distant shafts beneath grates and catwalks |

**Checkpoint**

Walk from a narrow passage into a bay assembled from reusable pieces.
Pass behind a pillar and cross a shaft. Compare scale, visibility and
frame times with the showcase before generating more rooms.

## D. Procedural world

| Order | Branch | Deliverable |
| --- | --- | --- |
| 24 | `feat/sector-system` | Sector identity, boundaries and names |
| 25 | `feat/room-generation` | Maintenance rooms, industrial bays and utility chambers |
| 26 | `feat/corridor-system` | Walkable corridors and catwalks |
| 27 | `feat/door-system` | Doorways and room transitions |
| 28 | `feat/dungeon-generation` | Seeded room connections and spawn placement |
| 29 | `feat/world-validation` | Reachability, safe spawns and bounded retries |
| 30 | `feat/dungeon-regeneration` | R rebuilds the layout while preserving the run |

**Checkpoint**

Reproduce a sector from its seed, reach every required
room and regenerate safely without losing health or progress.

## E. Playable run

| Order | Branch | Deliverable |
| --- | --- | --- |
| 31 | `feat/game-states` | Menu, playing and game-over transitions |
| 32 | `feat/telemetry-hud` | Connect sector names to the existing combat HUD |
| 33 | `feat/death-respawn` | End an attempt and start a fresh run |

**Checkpoint**

Start from the menu, explore, fight, die and restart. Review the
[Phase 1 criteria](PROJECT_SCOPE.md#phase-1-acceptance-criteria).

## Longer-term progression

Build on the starter pair with weapon discoveries, swaps and modifiers.
The later persistent town can unlock more starting equipment through the
[profile boundary](ARCHITECTURE.md#target-ownership). Plan bosses and
distribution separately. See [open decisions](GAMEPLAY.md#open-decisions)
before defining resource retention, inventory or extraction.
