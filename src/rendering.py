"""Rendering helpers: background and sprites drawn through the camera."""

import pygame

from . import config
from .camera import Camera
from .planet import Planet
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


def draw_planet(surface: pygame.Surface, camera: Camera, planet: Planet) -> None:
    sx, sy = camera.world_to_screen(planet.x, planet.y)
    rect = planet.sprite.get_rect(center=(int(sx), int(sy)))
    surface.blit(planet.sprite, rect.topleft)


def draw_player(surface: pygame.Surface, camera: Camera, player: Player) -> None:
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
        rotated = pygame.transform.rotate(frame, -player.angle)
        rect = rotated.get_rect(center=(int(sx), int(sy)))
        surface.blit(rotated, rect.topleft)

    if not player.alive and player.explosion_active:
        exp = player.explosion.current_frame
        erect = exp.get_rect(center=(int(sx), int(sy)))
        surface.blit(exp, erect.topleft)


def _tint_solid(
    frame: pygame.Surface, rgb: tuple[int, int, int], alpha: int
) -> pygame.Surface:
    """Overlay `frame` with a colored tint masked to its silhouette."""
    overlay = frame.copy()
    overlay.fill((*rgb, max(0, min(255, alpha))), special_flags=pygame.BLEND_RGBA_MULT)
    tinted = frame.copy()
    tinted.blit(overlay, (0, 0))
    return tinted


def present_world(
    window: pygame.Surface, world_surface: pygame.Surface, zoom: float
) -> None:
    """Scale the world surface by `zoom` around its center and blit to window.

    Uses pygame.transform.scale (nearest-neighbor) to keep pixel art crisp.
    """
    if zoom == 1.0:
        window.blit(world_surface, (0, 0))
        return
    w, h = world_surface.get_size()
    scaled = pygame.transform.scale(world_surface, (int(w * zoom), int(h * zoom)))
    sw, sh = scaled.get_size()
    ww, wh = window.get_size()
    window.blit(scaled, ((ww - sw) // 2, (wh - sh) // 2))
