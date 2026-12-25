# VOIDBOUND

A real-time action roguelike for Windows, built with Python and Pygame.
Play as a scavenger exploring a decaying industrial arcology. The goal for
Phase 1 is a procedurally generated dungeon where cramped maintenance tunnels
open onto vast machinery bays and catwalks cross deep shafts.

## Playable today

Explore a handcrafted, torchlit arena. Move around pillars and broken walls
while five enemies pursue you and attack at close range. The camera follows
the player and the HUD displays current health.

The prototype uses top-down tiles and placeholder characters. The second room
exists in code but has no playable entrance yet. You can evade enemies, but
player attacks and dashing are still planned. At zero HP, close and relaunch
the game to restart.

## Project guide

- [Project scope](PROJECT_SCOPE.md) covers the industrial art direction and Phase 1 goals.
- [Architecture](ARCHITECTURE.md) explains current systems and planned changes.
- [Roadmap](ROADMAP.md) lists the development sequence and playable checkpoints.
- [Agent guide](AGENTS.md) records the repository workflow for coding assistants.

## Run the game on Windows

Open PowerShell in the folder containing `main.py`. If you already have a
`.venv` folder, skip to [Launch the game](#launch-the-game).

### First-time setup

Install Python 3.12 with the Windows Python launcher, then run these commands
once per checkout. The development dependencies include pytest and Ruff.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

### Launch the game

For a standard virtual environment, run

```powershell
.\.venv\Scripts\python.exe main.py
```

If your checkout uses the portable Python installation under `.venv\tools`,
run this instead

```powershell
.\.venv\tools\python.exe main.py
```

| Control | Action |
| --- | --- |
| WASD or arrow keys | Move in eight directions |
| F11 | Toggle fullscreen |
| Escape or window close button | Quit |

The game renders at 640 x 360 and scales in whole-number steps. Black borders
fill any extra space. The minimum window size is 640 x 360.

Edit `src/voidbound/core/settings.py` to change the window size, title,
target frame rate or colours. Restart the game to apply changes.

## Development checks

Run this block from the project root to select the local Python interpreter
and run the four checks locally. GitHub Actions runs them on pull requests
targeting `main` and on pushes to `main`, including merges.

```powershell
$python = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    $python = ".\.venv\tools\python.exe"
}

# Run the tests
& $python -m pytest -q

# Check linting and formatting without editing files
& $python -m ruff check .
& $python -m ruff format --check .

# Build a Python wheel in dist/
& $python -m pip wheel --no-deps --wheel-dir dist .
```

To apply formatting changes, run `& $python -m ruff format .` in the same
PowerShell session.
