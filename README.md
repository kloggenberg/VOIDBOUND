# VOIDBOUND

A top-down action roguelike built with Python and Pygame.
The foundation currently supports moving a placeholder square around a window.

## Windows setup

With Python 3.12 installed, run these commands in PowerShell from the project root.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe main.py
```

Use WASD or the arrow keys to move. Press Escape to quit.

Run the movement tests with ` .\.venv\Scripts\python.exe -m pytest `.
