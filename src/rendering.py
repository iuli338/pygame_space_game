"""Rendering helpers: background and sprites drawn through the camera.

All world-space draws multiply sizes by camera.zoom and plot via
camera.world_to_screen (which also applies zoom). Sprites are scaled per
draw rather than scaling a giant world surface — this avoids the clipping
that happened when zoom-out shrunk the world buffer below world size.
"""

import math

import pygame

from . import config
from .big_space_entity import BigSpaceEntity
from .camera import Camera
from .player import Player


def load_background(window_size: tuple[int, int]) -> pygame.Surface | None:
    """Load the static background pre-scaled to the window size."""
    if not config.BACKGROUND_PATH.exists():
        return None
    bg = pygame.image.load(str(config.BACKGROUND_PATH)).convert()
    if bg.get_size() != window_size:
        bg = pygame.transform.scale(bg, window_size)
    return bg


def draw_background(window: pygame.Surface, bg: pygame.Surface | None) -> None:
    """Draw the background directly to the window — ignores camera and zoom."""
    if bg is None:
        window.fill(config.BG_FALLBACK_COLOR)
    else:
        window.blit(bg, (0, 0))


_player_marker_sprite: pygame.Surface | None = None


def _player_marker() -> pygame.Surface:
    global _player_marker_sprite
    if _player_marker_sprite is None:
        _player_marker_sprite = pygame.image.load(
            str(config.HINT_ARROW_SPRITE)
        ).convert_alpha()
    return _player_marker_sprite


def _scale_sprite(sprite: pygame.Surface, scale: float) -> pygame.Surface:
    if scale == 1.0:
        return sprite
    w = max(1, int(sprite.get_width() * scale))
    h = max(1, int(sprite.get_height() * scale))
    return pygame.transform.scale(sprite, (w, h))


def _clip_line_to_rect(
    x1: float, y1: float, x2: float, y2: float, w: float, h: float
) -> tuple[float, float, float, float] | None:
    """Cohen–Sutherland line clipping against rect (0, 0, w, h).

    Returns the clipped endpoints, or None if the line is entirely outside.
    Handles huge coordinates (e.g. a target millions of px off-screen) by
    only feeding pygame values that fit in the window.
    """
    INSIDE, LEFT, RIGHT, BOTTOM, TOP = 0, 1, 2, 4, 8

    def code(x: float, y: float) -> int:
        c = INSIDE
        if x < 0:
            c |= LEFT
        elif x > w:
            c |= RIGHT
        if y < 0:
            c |= TOP
        elif y > h:
            c |= BOTTOM
        return c

    c1 = code(x1, y1)
    c2 = code(x2, y2)
    for _ in range(8):  # bounded for safety
        if not (c1 | c2):
            return x1, y1, x2, y2
        if c1 & c2:
            return None
        c_out = c1 or c2
        if c_out & TOP:
            x = x1 + (x2 - x1) * (0 - y1) / (y2 - y1)
            y = 0.0
        elif c_out & BOTTOM:
            x = x1 + (x2 - x1) * (h - y1) / (y2 - y1)
            y = h
        elif c_out & RIGHT:
            y = y1 + (y2 - y1) * (w - x1) / (x2 - x1)
            x = w
        else:  # LEFT
            y = y1 + (y2 - y1) * (0 - x1) / (x2 - x1)
            x = 0.0
        if c_out == c1:
            x1, y1 = x, y
            c1 = code(x1, y1)
        else:
            x2, y2 = x, y
            c2 = code(x2, y2)
    return None


def draw_target_line(
    window: pygame.Surface,
    camera: Camera,
    start_world: tuple[float, float],
    end_world: tuple[float, float],
) -> None:
    """Draw a line from start to end in world coords, clipped to the window."""
    sx1, sy1 = camera.world_to_screen(*start_world)
    sx2, sy2 = camera.world_to_screen(*end_world)
    sw, sh = window.get_size()
    clipped = _clip_line_to_rect(sx1, sy1, sx2, sy2, sw, sh)
    if clipped is None:
        return
    x1, y1, x2, y2 = clipped
    pygame.draw.line(
        window,
        config.TARGET_LINE_COLOR,
        (x1, y1),
        (x2, y2),
        config.TARGET_LINE_WIDTH_WORLD,
    )


def prewarm_entity_cache(entities) -> None:
    """Pre-populate each entity's scaled-sprite cache for every zoom level.

    Skips sizes below the dot threshold (handled as a solid dot) and above
    the max render size (skipped at draw time — pre-caching them would blow
    up memory, e.g. a 1600-px sun at zoom 100000 = 160M-px surface).
    """
    for e in entities:
        base = e.sprite.get_width()
        for z in config.ZOOM_LEVELS:
            size = base * z
            # Only pre-warm the shrink cache. Upward scaling is on-the-fly.
            if config.ENTITY_MIN_SPRITE_PX <= size <= base:
                e.scaled_sprite(int(size))


def draw_orbit_ring(
    window: pygame.Surface,
    camera: Camera,
    center: tuple[float, float],
    radius: float,
) -> None:
    """Draw an orbit ring around `center` with world-space `radius`.

    Two regimes:
      - Small/medium ring (on-screen radius <= RING_MAX_FULL_CIRCLE_PX):
        cull, then draw a real circle.
      - Huge ring: draw a tangent line at the point of the ring nearest
        the window. Visually equivalent to the arc at that scale and
        computationally trivial (pygame clips the line).
    """
    cx, cy = camera.world_to_screen(*center)
    sw, sh = window.get_size()
    r = max(1, int(radius * camera.zoom))

    if r <= config.RING_MAX_FULL_CIRCLE_PX:
        # Bounding-box cull.
        if cx + r < 0 or cx - r > sw or cy + r < 0 or cy - r > sh:
            return
        # Skip if the whole window lies inside or outside the ring.
        # Min distance from ring center to the window *rectangle* is the
        # nearest point on the rect (not a corner — corners overestimate
        # when the center is to the side of the rect).
        dx_out = max(0.0, 0 - cx, cx - sw)
        dy_out = max(0.0, 0 - cy, cy - sh)
        min_dist = math.hypot(dx_out, dy_out)
        # Max distance is always to the farthest corner.
        corners = [(0, 0), (sw, 0), (0, sh), (sw, sh)]
        max_dist = max(math.hypot(x - cx, y - cy) for (x, y) in corners)
        if max_dist < r - 2 or min_dist > r + 2:
            return
        pygame.draw.circle(
            window,
            config.ORBIT_RING_COLOR,
            (int(cx), int(cy)),
            r,
            width=1,
        )
        return

    # Huge ring: tangent line at the closest ring point to the window center.
    wcx, wcy = sw / 2, sh / 2
    dx = wcx - cx
    dy = wcy - cy
    dist = math.hypot(dx, dy)
    if dist == 0:
        return
    ux, uy = dx / dist, dy / dist
    tx = cx + ux * r
    ty = cy + uy * r
    # Skip if the tangent point is way off the window — ring isn't near us.
    if tx < -sw or tx > sw * 2 or ty < -sh or ty > sh * 2:
        return
    px, py = -uy, ux
    length = max(sw, sh) * 2
    pygame.draw.line(
        window,
        config.ORBIT_RING_COLOR,
        (tx - px * length, ty - py * length),
        (tx + px * length, ty + py * length),
        1,
    )


def _draw_entity_stretched(
    window: pygame.Surface,
    entity: BigSpaceEntity,
    sx: float,
    sy: float,
    screen_size: float,
) -> None:
    """Render a huge entity as a small grid of sampled sprite pixels.

    When the camera is effectively "inside" the sprite (screen_size is big
    enough that one sprite pixel covers much of the window), allocating a
    scaled version of the whole sprite explodes memory. Instead, sample a
    small NxN neighborhood of sprite pixels around the camera's projected
    position and draw each as a plain rectangle. Cost is constant (N*N
    draws), regardless of zoom.
    """
    sw, sh = window.get_size()
    src_w = entity.sprite.get_width()
    src_h = entity.sprite.get_height()
    zoom = screen_size / src_w  # screen px per sprite px (same on both axes)
    if zoom <= 0:
        return

    # Camera center is `window center` in screen coords; find which sprite
    # pixel that corresponds to.
    left = sx - screen_size / 2
    top = sy - screen_size / 2
    center_x_px = (sw / 2 - left) / zoom
    center_y_px = (sh / 2 - top) / zoom
    cx_px = int(center_x_px)
    cy_px = int(center_y_px)

    grid = config.ENTITY_SURFACE_GRID
    half_grid = grid // 2
    # Sub-pixel offset within the center pixel, converted to screen px.
    frac_x = (center_x_px - cx_px) * zoom
    frac_y = (center_y_px - cy_px) * zoom

    tile_size = max(1, int(zoom + 1))
    for gy in range(-half_grid, half_grid + 1):
        py = cy_px + gy
        if py < 0 or py >= src_h:
            continue
        # Screen position of this sprite pixel's top edge.
        screen_y = sh / 2 - frac_y + gy * zoom - zoom / 2
        if screen_y + zoom < 0 or screen_y > sh:
            continue
        for gx in range(-half_grid, half_grid + 1):
            px = cx_px + gx
            if px < 0 or px >= src_w:
                continue
            screen_x = sw / 2 - frac_x + gx * zoom - zoom / 2
            if screen_x + zoom < 0 or screen_x > sw:
                continue
            r, g, b, a = entity.sprite.get_at((px, py))
            if a == 0:
                continue
            pygame.draw.rect(
                window,
                (r, g, b),
                pygame.Rect(int(screen_x), int(screen_y), tile_size, tile_size),
            )


def draw_entity(
    window: pygame.Surface,
    camera: Camera,
    entity: BigSpaceEntity,
    player: Player | None = None,
    allow_stretched: bool = False,
) -> None:
    """Decide what to draw for `entity` based on its on-screen diameter.

    Rules (priority order):
      1) Cull if the bounding box is entirely off the window.
      2) If screen size is above ENTITY_MAX_SPRITE_PX:
           - If `allow_stretched` is True, render the visible portion of the
             sprite via _draw_entity_stretched (memory-bounded).
           - Otherwise, skip (sprite dwarfs the window; not worth scaling).
      3) If screen size is below ENTITY_MIN_SPRITE_PX, draw a small marker
         dot so "there's something here" still reads.
      4) Otherwise draw the scaled sprite.
    """
    sx, sy = camera.world_to_screen(entity.x, entity.y)
    screen_size = entity.sprite.get_width() * camera.zoom
    sw, sh = window.get_size()

    # 1) Cull. Use at least the marker-dot size for the bounding box so
    #    sub-pixel entities near the edge still get their dot drawn.
    half = max(screen_size, config.ENTITY_MARKER_DOT_PX) / 2
    if sx + half < 0 or sx - half > sw or sy + half < 0 or sy - half > sh:
        return

    if screen_size > config.ENTITY_MAX_SPRITE_PX:
        if allow_stretched:
            _draw_entity_stretched(window, entity, sx, sy, screen_size)
        # else: skip
    elif screen_size < config.ENTITY_MIN_SPRITE_PX:
        # 3) Too small — marker dot.
        pygame.draw.circle(
            window,
            entity.dominant_rgb,
            (int(sx), int(sy)),
            max(1, config.ENTITY_MARKER_DOT_PX // 2),
        )
    else:
        # 4) Normal range — scaled sprite (cached if shrinking).
        sprite = entity.scaled_sprite(int(screen_size))
        rect = sprite.get_rect(center=(int(sx), int(sy)))
        window.blit(sprite, rect.topleft)

    # Selected-target ring — a cyan ring around the sprite (or marker dot).
    if player is not None and player.target is entity:
        ring_r = max(
            config.ENTITY_MARKER_DOT_PX,
            int(screen_size / 2) + config.TARGET_WORLD_RING_PAD_PX,
        )
        if ring_r <= config.RING_MAX_FULL_CIRCLE_PX:
            pygame.draw.circle(
                window,
                config.TARGET_RING_COLOR,
                (int(sx), int(sy)),
                ring_r,
                width=config.TARGET_RING_WIDTH,
            )



def draw_player(window: pygame.Surface, camera: Camera, player: Player) -> None:
    sx, sy = camera.world_to_screen(player.x, player.y)

    # Melted ships don't render at all (only the brief explosion shows)
    if not (not player.alive and player.melted):
        frame = player.frame
        if not player.alive:
            frame = _tint_solid(
                frame, config.PLAYER_DEAD_TINT_COLOR, config.PLAYER_DEAD_TINT_ALPHA
            )
        elif player.damage_intensity > 0.0:
            frame = _tint_solid(
                frame,
                config.SUN_DAMAGE_TINT_COLOR,
                int(config.SUN_DAMAGE_TINT_MAX_ALPHA * player.damage_intensity),
            )
        # Ship art is 32 px; remap so it represents PLAYER_REAL_SIZE_KM in the world.
        real_world_px = config.PLAYER_REAL_SIZE_KM / config.KM_PER_WORLD_UNIT
        art_to_world = real_world_px / max(frame.get_width(), frame.get_height())
        scale = camera.zoom * art_to_world
        rendered_size = max(frame.get_width(), frame.get_height()) * scale

        if rendered_size >= config.PLAYER_MIN_VISIBLE_SCREEN_PX:
            frame = _scale_sprite(frame, scale)
            rotated = pygame.transform.rotate(frame, -player.angle)
            rect = rotated.get_rect(center=(int(sx), int(sy)))
            window.blit(rotated, rect.topleft)
        else:
            # Too small to see — blink a rotated arrow marker instead
            on = (
                math.sin(
                    pygame.time.get_ticks() / 1000.0
                    * math.tau
                    * config.PLAYER_MARKER_BLINK_HZ
                )
                >= 0
            )
            if on:
                arrow = _player_marker()
                rotated = pygame.transform.rotate(arrow, -player.angle)
                rect = rotated.get_rect(center=(int(sx), int(sy)))
                window.blit(rotated, rect.topleft)

    if not player.alive and player.explosion_active:
        exp = player.explosion.current_frame
        real_world_px = config.PLAYER_REAL_SIZE_KM / config.KM_PER_WORLD_UNIT
        art_to_world = real_world_px / max(exp.get_width(), exp.get_height())
        exp = _scale_sprite(exp, camera.zoom * art_to_world)
        if max(exp.get_size()) >= 1:
            erect = exp.get_rect(center=(int(sx), int(sy)))
            window.blit(exp, erect.topleft)


def _tint_solid(
    frame: pygame.Surface, rgb: tuple[int, int, int], alpha: int
) -> pygame.Surface:
    """Overlay `frame` with a colored tint masked to its silhouette."""
    overlay = frame.copy()
    overlay.fill((*rgb, max(0, min(255, alpha))), special_flags=pygame.BLEND_RGBA_MULT)
    tinted = frame.copy()
    tinted.blit(overlay, (0, 0))
    return tinted
