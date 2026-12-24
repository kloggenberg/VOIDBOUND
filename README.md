# VOIDBOUND

VOIDBOUND is a top-down action roguelike built with Python and Pygame.
The current prototype opens a resizable 1280 x 720 window with a movable purple square.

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
and run the four checks used by pull requests targeting `main`.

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
