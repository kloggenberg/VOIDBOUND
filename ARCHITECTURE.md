# VOIDBOUND architecture

## Current implementation

[main.py](main.py) starts the loop in [core/game.py](src/voidbound/core/game.py).
All package paths below are relative to `src/voidbound/`.

| Area | Current responsibilities |
| --- | --- |
| `core/` | Input, fixed-step simulation, camera and display scaling |
| `entities/` | Player movement, health and invulnerability, enemy pursuit and attacks |
| `systems/collision.py` | Axis-separated movement against solid rectangles |
| `progression/run.py` | Player creation, room entry and world replacement |
| `world/` | Room layouts, tiles, spawns and active room management |
| `rendering/` | Terrain artwork, decoration, lighting and frame composition |
| `ui/hud.py` | Screen-space player health display |

[Run](src/voidbound/progression/run.py) owns the player and the current
[World](src/voidbound/world/world.py). Each world tracks its rooms and
active location. Each `RoomState` holds the room, enemies, bounds and solid
rectangles. Bounds come from grid dimensions, so world construction needs
no rendered surfaces. Only the active room updates.

[Renderer](src/voidbound/rendering/renderer.py) draws once per frame after
simulation ticks. It follows the player, draws terrain, applies lighting,
draws enemies and the player, then draws the HUD. Display scaling and
presentation remain in `core/display.py`.

[Terrain rendering](src/voidbound/rendering/tiles.py) builds artwork and
torch positions together on first use. The renderer caches them by tilemap
identity across room visits. Weak keys allow a discarded map's cache entry
to expire. Layouts are static after creation. Replace the map to change the
layout. Walls still share the floor surface until the depth-ordering work.

## Target ownership

The [roadmap](ROADMAP.md) extends these boundaries as features arrive.

| Owner | Holds | Lifetime |
| --- | --- | --- |
| Game | Display, input, clock and current state | Application |
| Profile, later | Permanent unlocks and town progress | Across runs |
| Run | Player, temporary upgrades, inventory, seed and current world | One attempt |
| World | Sectors, rooms, connections and active location | One generated layout |
| Room state | Tiles, spawn points, local enemies and environmental state | Until the layout is replaced |
| Renderer | Camera, artwork, light masks and cached terrain | Rebuildable from world data |

### Lifecycle

| Action | Preserve | Replace or update |
| --- | --- | --- |
| Enter another room | Player, health, run inventory and visited rooms | Active room, entry position and camera bounds |
| Regenerate with R | Player instance, health, inventory and run progress | Layout seed, world, spawns and map-dependent render caches |
| Restart after death | Settings and future profile | Entire run, including player and world |

`Run.enter_room(name)` selects a room and positions the existing player at
its spawn. `Run.replace_world(world)` takes a prepared world and places the
same player at its active room's spawn. Neither operation heals or revives
the player. Create a new `Run` with a fresh world to start another attempt.
The R shortcut, inventory, restart flow and permanent profiles are planned.

## Simulation and state transitions

- `core/timing.py` accumulates elapsed milliseconds as thousandths of a
  tick. Movement, collision, enemy AI and combat use a fixed 1/60 second
  per tick. After a stall the loop runs at most five ticks per frame,
  discards excess whole ticks and carries the fractional remainder.
- Poll events and sample held movement once per display frame. Reuse that
  input for zero or more simulation ticks. Draw once per frame and advance
  lighting using elapsed frame time. Future one-shot actions such as dash
  should queue until the next tick and fire once.
- `states/` controls transitions from MENU to PLAYING, then GAME_OVER on
  death. Restart creates a new run. Only PLAYING advances the dungeon.
- Keep combat, movement timers and AI in simulation time. The camera and
  visual effects may interpolate between updates without moving hitboxes.

## World generation

`world/generator.py` takes a seed and generation settings. Use a local
random generator so cosmetic choices cannot alter the layout. Place rooms
of varying sizes, reserve a large bay, connect entrances with walkable
corridors and catwalks, then choose valid spawns.

Validate the player footprint and flood-fill from the start to every
required destination. Reject disconnected layouts before exposing them
to gameplay. Bound retries and keep the previous world if regeneration
fails. Record the seed for reproducing failures.

## Rendering and coordinate spaces

Keep placement and generation on a square grid. Convert tiles to world
pixels for movement, collision and draw anchors. Convert world positions
to internal canvas coordinates through the camera. Only the display
scales the finished canvas to the physical window.

For example, a pillar at tile (5, 4) with 32-pixel tiles occupies a
32×32 footprint beginning at (160, 128). Its bottom edge is at y = 160.
A 96-pixel sprite anchored to that edge begins at y = 64. The extra
artwork above the base never enlarges the collision rectangle.

### Planned frame order

1. Draw the distant shaft layer at a fraction of camera speed.
2. Draw cached floor sections, grates, markings and ground shadows.
3. Combine visible structures and entities in one draw list. Sort by
   footprint `rect.bottom` with stable tie-breaking. Cull using artwork
   bounds so a tall wall remains visible when its base is off screen.
4. Fade an overlapping structure when the player is behind it. Apply
   opacity per draw without modifying shared artwork.
5. Composite overhead details, particles, lighting and emissive highlights.
6. Draw HUD text in canvas coordinates, then scale and present.

For depth ordering, keep static floor caches
separate from sortable walls. Let the renderer resolve a tile or entity
identifier to a surface and anchor so replacing procedural artwork with
sprite sheets leaves the simulation unchanged. Profile the representative
sector before adding rendering dependencies or more complex caching.

## Verification

Cover lifecycle boundaries, reproducible generation, connectivity, combat
timers and collision with pytest. Use small rendering checks for draw order,
occlusion and camera offsets. Review readability, depth, motion and frame
time manually in the playable sector. See the [README](README.md) for commands.
