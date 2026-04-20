# Space Cruising

Top-down 2D pygame prototype. Player flies a 32×32 spaceship around a solar system, takes sun damage, respawns. Pixel-art style, 1600×900 window.

## Run
```
python main.py
```
Requires `pygame`. Assets must sit under `assets/`.

## Controls
- `W` thrust · `S` reverse · `A` / `D` rotate
- `Shift` 3× speed (held)
- `+` / `-` cycle zoom (4 steps)
- `F2` toggle off-screen direction hints
- `Esc` quit

## Structure
```
main.py                     # pygame loop, event handling, frame order
src/
  config.py                 # ALL tunables — always edit here first
  camera.py                 # follow + zoom; world→window translation
  player.py                 # movement, HP, sun damage, death/respawn
  planet.py                 # entity with world pos, sprite, minimap blip, hitbox
  animation.py              # Animation + AnimationManager (frame-based)
  rendering.py              # background, draw_planet/player, world-surface zoom blit
  minimap.py                # top-right radar (fixed axes, rotating player blip)
  direction_hint.py         # edge thumbnails + arrow + AU label + sun warning
  health_bar.py             # bottom-left HP bar
assets/
  backgrounds/              # static space background
  spaceships/spaceship1/    # idle + 2 boost frames
  spaceships/explosion/     # 4 death frames
  planets/                  # sun.png, planet_earth.png
  ui/                       # minimap blips, direction arrow, warning sign
```

## Core concepts
- **World coords**: floats. Sun at `(0,0)`, Earth at `(1000,1000)`. `WORLD_UNITS_PER_AU` converts to astronomical units for UI.
- **Frame loop in `main.py`**: update → draw background (direct to window) → draw world onto transparent `world_surface` → `present_world` scales the surface by `camera.zoom` and blits it → HUD (hints, minimap, health bar) drawn on window at native res.
- **Zoom**: whole world surface is nearest-neighbor scaled; individual sprites are never scaled. Background and UI are unaffected.
- **Animations**: `Animation(frames, fps, loop=True)` + `AnimationManager` for named state switching. Player uses `idle`/`boost`; explosion is a standalone non-looping animation.
- **Death/respawn**: ship enters sun's damage ramp (0.30 AU → 0.05 AU lethal) or hard-collides with the sun sprite (`Planet.collision_radius`). Dead ship is dark-gray tinted + explosion plays once (0.6s); respawn after 3s at `PLAYER_SPAWN_POS` with full HP. Touching the sun sets `player.melted` and hides the ship sprite during death.

## Rules for adding features
1. **New tunables go in `config.py` only** — never hardcode sizes, speeds, colors, paths.
2. **Time-based math uses `dt`** — rates (px/s, HP/s, Hz) multiplied by `dt` every frame.
3. **Keep layers separated**:
   - World entities render onto `world_surface` (via `camera.world_to_screen`).
   - HUD renders directly to `window` (unaffected by zoom).
   - Background is a pre-scaled surface blit at `(0,0)`.
4. **One small module per system** (`minimap.py`, `direction_hint.py`, `health_bar.py`, …). `__init__(window_size)` → `update(dt)` optional → `draw(window, …)`.
5. **Sprite convention**: 0° = up, clockwise positive angle (matches pygame rotate with `-angle`).
6. **New entities**: if it has a world position + sprite + minimap blip, it's probably a `Planet`. Add it to the `planets` list in `main.py`.
7. **Asset loading** in `__init__` (never every frame). Use `convert_alpha()` for sprites.
8. **Don't add docstring paragraphs or comments describing what code does** — only WHY (non-obvious intent, hidden constraints).
