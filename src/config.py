"""Central configuration for the game. Everything tunable lives here."""

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT_DIR / "assets"

# Display
WINDOW_WIDTH = 1600
WINDOW_HEIGHT = 900
PIXEL_SCALE = 1  # no upscale; render at native window resolution
RENDER_WIDTH = WINDOW_WIDTH
RENDER_HEIGHT = WINDOW_HEIGHT
FPS = 60
BG_FALLBACK_COLOR = (6, 6, 18)

# Sprite
SPRITE_SIZE = 32

# Player movement
PLAYER_ACCEL = 80.0          # forward thrust (px/s^2) in low-res units
PLAYER_REVERSE_ACCEL = 50.0  # reverse thrust (px/s^2)
PLAYER_MAX_SPEED = 160.0     # cap (px/s)
PLAYER_BOOST_MULT = 3.0      # shift multiplier for accel + max speed
PLAYER_LINEAR_DRAG = 0.6     # per-second drag coefficient (passive decel)
PLAYER_ROT_SPEED = 180.0     # degrees / second
PLAYER_SPAWN_POS = (1000.0, 1100.0)  # world coords, just below Earth

# Player health + sun damage
PLAYER_MAX_HP = 100.0
SUN_DAMAGE_START_AU = 0.30     # starts taking damage inside this distance
SUN_DAMAGE_LETHAL_AU = 0.05    # instant destruction at or below this distance
SUN_DAMAGE_MAX_DPS = 60.0      # HP/s at the lethal threshold (ramp upward from 0)
SUN_DAMAGE_TINT_COLOR = (255, 60, 30)     # red-orange overlay on the sprite
SUN_DAMAGE_TINT_MAX_ALPHA = 180           # alpha at full damage intensity

# Animation
BOOST_ANIM_FPS = 10.0

# Camera zoom
ZOOM_LEVELS = [4.0, 2.0, 1.0, 0.5]  # multipliers applied to low-res world -> render
ZOOM_DEFAULT_INDEX = 1

# Background
BACKGROUND_PATH = ASSETS_DIR / "backgrounds" / "openspace_background.png"

# Player spaceship
PLAYER_IDLE_SPRITE = ASSETS_DIR / "spaceships" / "spaceship1" / "spaceship1.png"
PLAYER_BOOST_FRAMES = [
    ASSETS_DIR / "spaceships" / "spaceship1" / "spaceship1_boost_1.png",
    ASSETS_DIR / "spaceships" / "spaceship1" / "spaceship1_boost_2.png",
]
PLAYER_EXPLOSION_FRAMES = [
    ASSETS_DIR / "spaceships" / "explosion" / f"spaceship_explosion_{i}.png"
    for i in range(1, 5)
]
PLAYER_EXPLOSION_DURATION = 0.6   # seconds, total time to play all frames once
PLAYER_RESPAWN_DELAY = 3.0        # seconds from death to respawn
PLAYER_DEAD_TINT_COLOR = (40, 40, 40)   # near-black gray
PLAYER_DEAD_TINT_ALPHA = 225

# Planets
PLANET_EARTH_SPRITE = ASSETS_DIR / "planets" / "planet_earth.png"
EARTH_WORLD_POS = (1000.0, 1000.0)
EARTH_MINIMAP_BLIP = ASSETS_DIR / "ui" / "earth_minimap_blip.png"

# Sun (center of the system, at world 0,0)
SUN_SPRITE = ASSETS_DIR / "planets" / "sun.png"
SUN_WORLD_POS = (0.0, 0.0)
SUN_MINIMAP_BLIP = ASSETS_DIR / "ui" / "sun_minimap_blip.png"

# Minimap
MINIMAP_SIZE = 128                     # pixels, square
MINIMAP_MARGIN = 8                     # distance from top-right corner
MINIMAP_WORLD_SPAN = 3000.0            # total world distance represented across minimap
MINIMAP_BORDER_COLOR = (255, 255, 255)
MINIMAP_BG_COLOR = (0, 0, 0, 180)
MINIMAP_PLAYER_BLIP = ASSETS_DIR / "ui" / "player_minimap_blip.png"
MINIMAP_PLAYER_BLINK_HZ = 2.5          # full on/off cycles per second

# Direction hints (off-screen entity indicators)
HINT_ENABLED_BY_DEFAULT = True
HINT_THUMB_SIZE = 32                    # pixels, square
HINT_EDGE_INSET = 40                    # pixels from the window edge
HINT_ARROW_SPRITE = ASSETS_DIR / "ui" / "ui_direction_arrow.png"
HINT_ARROW_GAP = 4                      # px between thumb edge and arrow base
HINT_DIST_TEXT_COLOR = (200, 200, 200)
HINT_DIST_TEXT_SIZE = 16
HINT_DIST_TEXT_GAP = 2                  # px between thumb bottom and distance label
HINT_WARNING_SPRITE = ASSETS_DIR / "ui" / "warning_sign_ui.png"
HINT_WARNING_GAP = 4                    # px between thumb right edge and warning icon
# Sun warning (shown on the sun's off-screen hint before entering damage range)
SUN_WARNING_START_AU = 0.6              # warning icon appears inside this distance
SUN_WARNING_BLINK_HZ_MIN = 0.1          # slow blink at SUN_WARNING_START_AU
SUN_WARNING_BLINK_HZ_MAX = 1.0          # fast blink at SUN_DAMAGE_START_AU (and closer)
# 1 AU = Earth-Sun distance in world units (sqrt(1000^2+1000^2) ≈ 1414.21)
WORLD_UNITS_PER_AU = 1414.21

# Health bar (bottom-left)
HEALTH_BAR_WIDTH = 220
HEALTH_BAR_HEIGHT = 16
HEALTH_BAR_MARGIN = 12
HEALTH_BAR_BG_COLOR = (0, 0, 0, 180)
HEALTH_BAR_BORDER_COLOR = (255, 255, 255)
HEALTH_BAR_FULL_COLOR = (80, 220, 90)
HEALTH_BAR_MID_COLOR = (230, 200, 60)
HEALTH_BAR_LOW_COLOR = (220, 60, 60)
HINT_HIDE_MARGIN = 48                   # entity must be this many px outside the window before the hint appears
