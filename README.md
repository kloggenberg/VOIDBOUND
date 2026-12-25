# VOIDBOUND

A real-time action roguelike for Windows, built with Python and Pygame.
Play as a scavenger exploring a decaying industrial arcology. The goal for
Phase 1 is a procedurally generated dungeon where cramped maintenance tunnels
open onto vast machinery bays and catwalks cross deep shafts.

The [Sector 03 showcase](#industrial-showcase) sets the visual and movement
direction for VOIDBOUND. The main game still runs the original arena while
we bring the projected view, animated scavenger and sprint into gameplay.

## Playable today

Explore a handcrafted, torchlit arena. Move around pillars and broken walls
while five enemies pursue you and attack at close range. The camera follows
the player and the HUD displays current health.

The prototype uses top-down tiles and placeholder characters. The second room
exists in code but has no playable entrance yet. You can evade enemies, but
player attacks and dashing are still planned. At zero HP, close and relaunch
the game to restart.

## Industrial showcase

Run the optional Sector 03 walkthrough with the same interpreter you use
for the regular game. From the project root in PowerShell, run

```powershell
$python = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $python)) { $python = ".\.venv\tools\python.exe" }
& $python main.py --showcase
```

Move with WASD or the arrow keys. Hold either Shift key to sprint at 1.6×
walking speed and release it to walk. Toggle fullscreen with F11 and quit
with Escape. The 1280 x 720 showcase canvas scales to fit the window or fullscreen
display. Borders appear only when the aspect ratio differs from 16:9.
Try diagonal movement, then walk to the four platform edges to see the camera follow and check how the sprite reads against the
floor and walls. Run without `--showcase` to return to the original game.

This art prototype maps a square movement area onto one painted platform.
The scavenger animates separately. Machinery is part of the backdrop.
Combat, procedural layouts and foreground occlusion are outside this demo.
See [artwork provenance and prompts](SHOWCASE_ART.md).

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

The regular game renders at 640 x 360 and scales in whole-number steps. Black borders
fill any extra space. The minimum window size is 640 x 360.

Edit `src/voidbound/core/settings.py` to change the window size, title,
target frame rate or colours. Restart the game to apply changes.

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
