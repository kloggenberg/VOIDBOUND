"""Configure the internal canvas, physical window, dungeon grid and lighting."""

WINDOW_TITLE = "VOIDBOUND"
# Canvas dimensions in pixels. Window resizing leaves gameplay coordinates intact.
INTERNAL_SIZE = (640, 360)
# Initial windowed size, twice the canvas dimensions by default.
WINDOW_SIZE = (1280, 720)
# Presentation cap. Simulation frequency is set separately in core/timing.py.
TARGET_FPS = 60
BACKGROUND_COLOR = "#100e18"
PLAYER_COLOR = "#c4a4ff"

# Tile side in world pixels. Map dimensions below count cells, including walls.
TILE_SIZE = 32
MAP_COLUMNS = 40
MAP_ROWS = 24
FLOOR_COLOR = "#292439"
WALL_COLOR = "#625674"
PILLAR_COLOR = "#918398"
ENEMY_COLOR = "#ef5350"

# RGB multipliers on a 0-255 scale. Higher values preserve more terrain colour.
AMBIENT_LIGHT = (120, 120, 155)
# Light radii use internal pixels, before display scaling.
PLAYER_LIGHT_RADIUS = 160
TORCH_LIGHT_RADIUS = 112
