# VOIDBOUND architecture

## Current implementation

[main.py](main.py) starts [the Sector 03 loop](src/voidbound/showcase/bay.py)
by default. The existing `--showcase` option follows the same path.
All package paths below are relative to `src/voidbound/`.

The bay uses the shared display, input, fixed-step clock and player.
[DeckProjection](src/voidbound/core/projection.py) maps room-local positions
to artwork coordinates before camera translation. Each room supplies its
world dimensions, top corner, half-width and two vertical spans.
[Sector 03](src/voidbound/showcase/projection.py) maps a 512 x 512 movement
area onto the painted bay. Its bilinear mapping
accounts for different slopes at the near and far edges. Steering converts
screen-relative steps back to world velocities before player movement.

After display creation, the bay creates one [AssetManager](src/voidbound/rendering/assets.py)
for the session. It caches images by filename, alpha mode and output size.
The scavenger cache retains prepared walk and sprint frames, allowing the
source sheets to be released. Treat shared surfaces as read-only and copy
them before applying per-instance changes.

[CharacterSprite](src/voidbound/rendering/character.py) owns its gait and
draws the shared pose and its contact shadow. Each fixed tick advances its
gait using actual projected displacement after collision. Drawing a frame
leaves the stride unchanged.

[BayView](src/voidbound/showcase/view.py) gives the shared
[Camera](src/voidbound/core/camera.py) the projected foot position.
Sector 03 starts at viewport origin (128, 52) and follows a point 55 pixels
above the feet. The camera clamps the target to the artwork before smoothing,
retaining fractional motion between frames. The backdrop, lights, dust and
character share one rounded viewport. The sector label stays fixed on screen.
The original arena continues to use instant tracking in world coordinates.

Sector 03 samples the pointer once per frame. `Display.window_to_canvas`
uses the presentation rectangle to remove window scaling and borders.
`aim_target` adds the viewport origin and inverts the deck projection.
`Player.aim_dir` stores the normalised world direction independently of
the stride. The reticle uses the same canvas point directly. Losing mouse
focus or entering a border hides the reticle and preserves the last aim.

Space captures the movement heading or the direction to the pointer in
the displayed viewport. The next fixed tick consumes that request once.
The player's [Dash](src/voidbound/systems/dash.py) tracks the locked
heading, protection and cooldown separately from hit recovery. Each tick
converts projected dash travel into world velocity for normal collision
handling. The character renderer stamps fading copies of the current pose
at previous projected positions only when the player actually moves.

### Original arena and reusable systems

`main.py --arena` starts [core/game.py](src/voidbound/core/game.py).
The arena owns the current combat and room integration. Sector 03 creates
its player directly and has yet to adopt the arena's run and world systems.

| Area| Area | Current responsibilities |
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
  lighting using elapsed frame time. Queue one-shot actions until the
  next tick and fire them once.
- The planned `states/` package will control transitions from MENU to PLAYING, then GAME_OVER on
  death. Restart creates a new run. Only PLAYING advances the dungeon.
- Keep combat, movement timers and AI in simulation time. The camera and
  visual effects may interpolate between updates without moving hitboxes.

## Weapon ownership

Each player owns a [Loadout](src/voidbound/systems/weapons.py). The two
equipped weapons share immutable tuning data across players and keep their
own cooldowns. The combat system can call `try_start()` after checking
attack eligibility. An early request leaves the timer unchanged.

`Player.update` advances both timers in simulation seconds. Room entry and
layout replacement retain the player and both slots. The current respawn
helper creates a fresh starter pair. Permanent unlocks and death penalties
remain open design work.

## Planned Sector 03 combat

Build the [first fight](GAMEPLAY.md#the-first-fight) in the existing bay.
Keep the fixed-step loop, projection, camera and asset manager in place.

1. In `core/`, reuse the destination rectangle from `Display.present` to
   exclude window borders and scale the pointer into canvas pixels. Add the
   displayed camera viewport origin, then use `DeckProjection.unproject` to
   recover the world target. Keep the last valid aim if the cursor coincides
   with the player. Check alignment after resizing and toggling fullscreen.
2. Use the equipped definitions for attacks. Keep future charge balances
   and modifiers with the player and run. The profile owns starting unlocks.
3. Use `entities/` for actors and bolts. Resolve melee arcs, projectile hits,
   knockback, dash protection and charge changes in `systems/` against world
   footprints. Reuse collision and damage handling where applicable.
4. Project the target back to the canvas for the reticle. Keep visual
   feedback in `rendering/` and health, charge and cooldown indicators in
   `ui/`. Camera shake must leave world hitboxes unchanged.

## World generation

The planned `world/generator.py` will take a seed and generation settings. Use a local
random generator so cosmetic choices cannot alter the layout. Place rooms
of varying sizes, reserve a large bay, connect entrances with walkable
corridors and catwalks, then choose valid spawns.

Validate the player footprint and flood-fill from the start to every
required destination. Reject disconnected layouts before exposing them
to gameplay. Bound retries and keep the previous world if regeneration
fails. Record the seed for reproducing failures.

## Rendering and coordinate spaces

Keep generation on a square grid and resolve collisions in world pixels.
Project each world position onto the diagonal floor, subtract the projected
camera origin, then scale the completed canvas for display. For instance,
moving one tile along either world axis should move the anchor down the
screen, with one axis moving left and the other right.

For input, normalise the held direction in screen space and apply the walk
or sprint speed for one tick. Invert that projected step to get a world
displacement. Resolve each world axis against solids. Project the actual
displacement back to determine stride direction and distance for animation.
A blocked player stays idle even while Shift is held.

Anchor tall artwork at its projected base. A taller pillar can cover more
of the screen while retaining the same collision footprint and depth key.

### Planned frame order

1. Draw the distant shaft layer at a fraction of camera speed.
2. Draw cached floor sections, grates, markings and ground shadows.
3. Combine visible structures and entities in one draw list. Sort by
   the projected Y coordinate of each footprint base with stable
   tie-breaking. Cull using artwork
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
