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
PLAYER_ACCEL = 1.5           # forward thrust (px/s^2) — slow "rocket" feel
PLAYER_REVERSE_ACCEL = 1.5   # reverse thrust (px/s^2) — matches forward so auto-brake has full authority
PLAYER_MAX_SPEED = 1.0       # base cap (px/s); 1 px ~ 870 km
PLAYER_LINEAR_DRAG = 0.6     # per-second drag coefficient (passive decel)
PLAYER_ROT_SPEED = 180.0     # degrees / second
# Flight speed multiplier (scales thrust and cap). Persists between presses.
# W grows it, S shrinks it. When neither is held, it decays passively.
# Exponential ramps so hold-time feels consistent regardless of current speed.
FLIGHT_MULT_MIN = 1.0
FLIGHT_MULT_MAX = 100000.0
FLIGHT_MULT_GROW_PER_SEC = 4.0          # factor per second of holding W
FLIGHT_MULT_SHRINK_PER_SEC = 4.0        # factor per second of holding S
FLIGHT_MULT_DECAY_PER_SEC = 1.5         # passive factor per second when neither W nor S held
PLAYER_OVERSPEED_DRAG = 0.9             # extra drag when speed exceeds the current cap (1/s)

# Flight assistant arrival — threshold at which the auto-pilot declares "arrived"
# and clears the target. Measured as ratio of current speed to speed cap.
FLIGHT_ASSIST_ARRIVED_SPEED_FRAC = 0.05
FLIGHT_ASSIST_BRAKE_MARGIN = 3.0         # brake when stop-distance is ≥ remaining / this
# Spawn right next to Earth (Earth at (0, 172_000))
PLAYER_SPAWN_POS = (0.0, 172000.0 - 100.0)

# Player health + sun damage
PLAYER_MAX_HP = 100.0
SUN_DAMAGE_START_AU = 0.30     # starts taking damage inside this distance
SUN_DAMAGE_LETHAL_AU = 0.05    # instant destruction at or below this distance
SUN_DAMAGE_MAX_DPS = 60.0      # HP/s at the lethal threshold (ramp upward from 0)
SUN_DAMAGE_TINT_COLOR = (255, 60, 30)     # red-orange overlay on the sprite
SUN_DAMAGE_TINT_MAX_ALPHA = 180           # alpha at full damage intensity

# Animation
BOOST_ANIM_FPS = 10.0

# Camera zoom — spans from ship-detail close-up out to seeing the whole system.
# Ordered so index 0 is maximally zoomed-in; zoom_in() decrements index.
# Rough meaning (1 px = 870 km at zoom 1):
#   280000  ship-detail view (100 m ship ≈ 32 px)
#      300  inside the planet surface (a handful of sprite pixels fill the window)
#       30  close planet surface (still too zoomed out to see the ship)
#       10  planet-in-frame
#        3  nearby space
#        1  sun-scale detail
#        0.3 inner-system close
#        0.1 inner-system overview
#        0.03 Mercury/Venus orbits fit
#        0.01 Earth orbit fits
#        0.003 whole system (Mars orbit fits)
#        0.001 outer-system room (≈ 9 AU across)
ZOOM_LEVELS = [280000.0, 300.0, 30.0, 10.0, 3.0, 1.0, 0.3, 0.1, 0.03, 0.01, 0.003, 0.001]
ZOOM_DEFAULT_INDEX = 5  # starts at zoom 1.0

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

# Ship visibility marker (shown when zoom makes the ship too small to see)
PLAYER_MIN_VISIBLE_SCREEN_PX = 2      # below this screen size, draw arrow marker instead
# Ship real size. 1 world px = 870 km. A 32-px sprite would be 27,840 km — huge.
# We keep the sprite art but scale it at render time so it represents the real
# ship size. 0.1 km ≈ 100 m, typical manned spacecraft. Adjust if you want a
# larger fictional cruiser that actually becomes visible at max zoom.
PLAYER_REAL_SIZE_KM = 0.1
PLAYER_MARKER_BLINK_HZ = 2.0          # on/off cycles per second

# Planets
PLANET_MINIMAP_BLIP = ASSETS_DIR / "ui" / "planet_minimap_blip.png"  # shared gray base
PLANET_EARTH_SPRITE = ASSETS_DIR / "planets" / "planet_earth.png"
EARTH_WORLD_POS = (0.0, 172000.0)              # 1.00 AU below sun
PLANET_MARS_SPRITE = ASSETS_DIR / "planets" / "mars_planet.png"
MARS_WORLD_POS = (226413.7, 130720.0)          # 1.52 AU @ 30°
# Textureless planets (procedural colored discs)
MERCURY_WORLD_POS = (58093.0, -33540.0)        # 0.39 AU @ 330°
MERCURY_COLOR = (170, 150, 130)                # dusty gray-tan
MERCURY_RADIUS = 12                            # sprite radius in world units
VENUS_WORLD_POS = (-107248.6, -61920.0)        # 0.72 AU @ 210°
VENUS_COLOR = (220, 190, 120)                  # pale yellow
VENUS_RADIUS = 16
# Orbit rings
ORBIT_RING_COLOR = (255, 255, 255)
ORBIT_RING_ALPHA = 48                   # ~19% opacity
# Entity rendering thresholds (applied by draw_entity on-screen sprite diameter).
# Below MIN:   draw a small "something here" marker dot.
# Above MAX:   skip rendering (player is inside the sprite or it dwarfs the window).
# In between:  draw the scaled sprite (cached if shrinking).
ENTITY_MIN_SPRITE_PX = 8
ENTITY_MAX_SPRITE_PX = 4096
ENTITY_SURFACE_GRID = 11               # sprite pixels to sample per axis when "inside" a sprite
SURFACE_MODE_MIN_ZOOM = 1000.0         # at or above this zoom, render only the closest planet as sampled rects + ship + UI
ENTITY_MARKER_DOT_PX = 6                # diameter of the "there's a planet here" dot

# Orbit ring thresholds.
# If on-screen radius <= MAX_FULL_CIRCLE, draw a real circle; otherwise draw
# a tangent line (the visible arc is effectively straight at that scale).
RING_MAX_FULL_CIRCLE_PX = 4000
PLANET_LANDING_MARGIN = 120             # padding beyond collision radius — used as the "arrival" zone for flight assist

# Sun (center of the system, at world 0,0)
SUN_SPRITE = ASSETS_DIR / "planets" / "sun.png"
SUN_SPRITE_SCALE = 1600                 # sun sprite rescaled to SUN_SPRITE_SCALE x SUN_SPRITE_SCALE
SUN_WORLD_POS = (0.0, 0.0)
SUN_MINIMAP_BLIP = ASSETS_DIR / "ui" / "sun_minimap_blip.png"

# Minimap
MINIMAP_SIZE = 192                     # pixels, square
MINIMAP_MARGIN = 8                     # distance from top-right corner
MINIMAP_WORLD_SPAN = 600000.0          # covers entire system (Mars orbit ~261_000)
MINIMAP_BORDER_COLOR = (255, 255, 255)
MINIMAP_BG_COLOR = (0, 0, 0, 180)
MINIMAP_PLAYER_BLIP = ASSETS_DIR / "ui" / "player_minimap_blip.png"
MINIMAP_PLAYER_BLINK_HZ = 2.5          # full on/off cycles per second

# Planet minimap (shown below the system minimap while above a landable planet)
PLANET_MINIMAP_GAP = 8                 # px between system minimap and planet minimap
PLANET_MINIMAP_VISIBLE_MULT = 1.0      # show when within landing_radius * this
PLANET_MINIMAP_LABEL_COLOR = (220, 230, 255)
PLANET_MINIMAP_LABEL_SIZE = 14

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
HINT_CORNER_MARGIN = 12                 # px from window top-left when showing the fixed danger panel
SUN_WARNING_THUMB = ASSETS_DIR / "ui" / "sun_warning_thumb.png"
# Sun warning (shown on the sun's off-screen hint before entering damage range)
SUN_WARNING_START_AU = 0.6              # warning icon appears inside this distance
SUN_WARNING_BLINK_HZ_MIN = 0.5          # slow blink at SUN_WARNING_START_AU
SUN_WARNING_BLINK_HZ_MAX = 2.0          # fast blink at SUN_DAMAGE_START_AU (and closer)
# 1 AU = Earth-Sun distance in world units (now matches real radius ratio to the sun)
WORLD_UNITS_PER_AU = 172000.0
# Real-world conversions for the speed HUD
KM_PER_WORLD_UNIT = 149597870.7 / WORLD_UNITS_PER_AU   # 1 AU in km ÷ 1 AU in px
LIGHT_SPEED_KMS = 299792.458                           # km/s

# Speed HUD (bottom-center)
SPEED_HUD_TEXT_COLOR = (200, 220, 255)
SPEED_HUD_FONT_SIZE = 18
SPEED_HUD_MARGIN_BOTTOM = 12
SPEED_HUD_LINE_SPACING = 2

# Speed bar (visual companion to the speed HUD)
SPEED_BAR_WIDTH = 260
SPEED_BAR_HEIGHT = 8
SPEED_BAR_GAP = 6                        # px between the bar and the speed numbers
SPEED_BAR_BG_COLOR = (0, 0, 0, 160)
SPEED_BAR_BORDER_COLOR = (200, 220, 255)
SPEED_BAR_FILL_COLOR = (80, 160, 255)
SPEED_BAR_TICK_COLOR = (200, 220, 255)
SPEED_BAR_TICK_OVERSHOOT = 3             # px the tick extends past top and bottom
SPEED_BAR_LABEL_COLOR = (200, 220, 255)
SPEED_BAR_LABEL_SIZE = 12
SPEED_BAR_LABEL_GAP = 2                  # px between tick bottom and label

# Zoom bar (mirrors the speed bar, sits above it)
ZOOM_BAR_WIDTH = 260
ZOOM_BAR_HEIGHT = 8
ZOOM_BAR_GAP = 6                         # px between the zoom bar and the speed bar block
ZOOM_BAR_BG_COLOR = (0, 0, 0, 160)
ZOOM_BAR_BORDER_COLOR = (200, 220, 255)
ZOOM_BAR_FILL_COLOR = (140, 110, 220)    # subtle violet to distinguish from the blue speed bar
ZOOM_BAR_TICK_COLOR = (200, 220, 255)
ZOOM_BAR_TICK_OVERSHOOT = 3
ZOOM_BAR_LABEL_COLOR = (200, 220, 255)
ZOOM_BAR_LABEL_SIZE = 12
ZOOM_BAR_LABEL_GAP = 2

# Flight-assist target selection
TARGET_RING_COLOR = (120, 220, 255)      # cyan — distinct from landing's yellow
TARGET_RING_WIDTH = 1
TARGET_MINIMAP_RING_RADIUS = 6           # px ring around the blip on the minimap
TARGET_WORLD_RING_PAD_PX = 6             # extra px beyond sprite radius when drawing in-world
TARGET_LINE_COLOR = (120, 220, 255)
TARGET_LINE_WIDTH_WORLD = 1
TARGET_LINE_WIDTH_MINIMAP = 1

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
