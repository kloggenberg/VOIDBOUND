# VOIDBOUND

A real-time action roguelike for Windows, built with Python and Pygame.
Play as a scavenger exploring a decaying industrial arcology. The goal for
Phase 1 is a procedurally generated dungeon where cramped maintenance tunnels
open onto vast machinery bays and catwalks cross deep shafts.

## Industrial showcase

Launch [the game](#launch-the-game) to explore Sector 03, Coolant Rib A.
This industrial bay is the foundation for future development. Walk or
sprint to the four edges of the deck to see the camera follow the scavenger.
Move the mouse to aim the cyan reticle independently of travel. The
scavenger's full-body animation still follows movement. Mouse buttons
do not fire weapons yet.

The deck is a single painted platform. The scavenger, lighting and dust
animate independently. Machinery is part of the backdrop. Combat, procedural
layouts and foreground occlusion are still planned for Sector 03.
See [artwork provenance and prompts](SHOWCASE_ART.md).

## Project guide

- [Project scope](PROJECT_SCOPE.md) covers the industrial art direction and Phase 1 goals.
- [Gameplay design](GAMEPLAY.md) describes planned combat and weapon progression.
- [Combat art direction](COMBAT_ART_DIRECTION.md) covers weapon designs, enemy silhouettes and effects.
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
| Mouse | Aim in Sector 03 |
| Space | Dash along movement or towards the reticle when stationary |
| Hold either Shift key | Sprint at 1.6 times walking speed in Sector 03 |
| F11 | Toggle fullscreen |
| Escape or window close button | Quit |

The 1280 x 720 canvas scales proportionally to fit the display. Borders
appear when the aspect ratio differs from 16:9.

### Launch options

- `main.py` and `main.py --showcase` both open Sector 03.
- `main.py --arena` opens the original 640 x 360 combat prototype. Five
  enemies pursue and attack the player. Evade them using the movement
  controls above. Relaunch after death to restart.

## Development checks

GitHub Actions runs eight checks on pull requests targeting `main` and on
pushes to `main`. A newer run for the same PR cancels its predecessor.
Each job has a ten-minute timeout and a separate pip download cache.

| Check | What it verifies |
| --- | --- |
| Build | Package a Python wheel on Windows |
| Tests and Tests (3.11) | Run headless pytest on Python 3.12 and 3.11 |
| Lint | Check Ruff rules, import order and a maximum complexity of 12 |
| Formatting | Check Ruff formatting without editing files |
| Documentation | Check public docstrings using Ruff's Google convention |
| Type Checking | Run mypy on the application and entry point |
| Security | Scan application code with Bandit and installed packages with pip-audit |

Open a workflow run in **Actions** to see test counts and coverage summaries.
Download the wheel or either Python version's test reports under **Artifacts**
within 14 days. Reports include JUnit XML, coverage XML and an HTML report.
Extract the report and open `html/index.html` to inspect uncovered lines.
Coverage establishes a baseline without a minimum percentage.

### Run checks locally

Use PowerShell in the project root. The optional tool dependencies are for
development only. Run the dependency audit in an isolated environment since
it checks all installed packages except editable projects.

```powershell
$python = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $python)) {
    $python = ".\.venv\tools\python.exe"
}

& $python -m pip install -e ".[dev,typing,security]"
& $python -m pytest -q --cov=voidbound --cov-branch --cov-report=term-missing
& $python -m ruff check .
& $python -m ruff check --select D .
& $python -m ruff format --check .
& $python -m mypy
& $python -m bandit -r src main.py
& $python -m pip_audit --skip-editable
& $python -m pip wheel --no-deps --wheel-dir dist .
```

To apply formatting changes, run `& $python -m ruff format .` in the same
PowerShell session.
