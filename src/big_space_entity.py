"""Base class for any big space body: planets, suns, moons, stations, etc.

Holds the pieces every such entity shares: a world position, a sprite, a
minimap blip, a pre-scaled thumbnail for UI hints, and a collision radius.
"""

from pathlib import Path

import pygame

from . import config


class BigSpaceEntity:
    def __init__(
        self,
        name: str,
        x: float,
        y: float,
        sprite: pygame.Surface | Path,
        minimap_blip_path: Path,
        collision_radius: float | None = None,
    ):
        self.name = name
        self.x = float(x)
        self.y = float(y)
        self.sprite = (
            sprite
            if isinstance(sprite, pygame.Surface)
            else pygame.image.load(str(sprite)).convert_alpha()
        )
        self.minimap_blip = pygame.image.load(str(minimap_blip_path)).convert_alpha()
        self.thumbnail = pygame.transform.scale(
            self.sprite, (config.HINT_THUMB_SIZE, config.HINT_THUMB_SIZE)
        )
        self.collision_radius = (
            collision_radius
            if collision_radius is not None
            else self.sprite.get_width() / 2
        )
        # Cache of the sprite pre-scaled at integer pixel sizes. Keyed by target
        # width (== height since sprites are square). Saves calling
        # pygame.transform.scale on the original every frame at low zoom.
        self._scaled_cache: dict[int, pygame.Surface] = {
            self.sprite.get_width(): self.sprite
        }
        # Dominant color for the tiny-dot fallback; computed lazily.
        self._dominant_rgb: tuple[int, int, int] | None = None
        # Surface-sized version of the sprite for the planet minimap; lazy.
        self._planet_map_surface: pygame.Surface | None = None
        self._planet_map_size: int = 0

    def scaled_sprite(self, size_px: int) -> pygame.Surface:
        """Return the sprite scaled to (size_px, size_px).

        Only cached when shrinking (target ≤ original). Upward scaling is
        done on-the-fly via transform.scale without caching — source sprites
        are small so the per-frame cost is modest, and we avoid the huge
        memory cost of caching many large copies.
        """
        size_px = max(1, int(size_px))
        base = self.sprite.get_width()
        if size_px > base:
            return pygame.transform.scale(self.sprite, (size_px, size_px))
        cached = self._scaled_cache.get(size_px)
        if cached is None:
            cached = pygame.transform.scale(self.sprite, (size_px, size_px))
            self._scaled_cache[size_px] = cached
        return cached

    def planet_map_surface(self, size: int) -> pygame.Surface:
        """Sprite stretched to a square map of `size` px, cached."""
        if self._planet_map_surface is None or self._planet_map_size != size:
            self._planet_map_surface = pygame.transform.scale(self.sprite, (size, size))
            self._planet_map_size = size
        return self._planet_map_surface

    @property
    def dominant_rgb(self) -> tuple[int, int, int]:
        if self._dominant_rgb is None:
            from .blip_tint import dominant_rgb as _dominant_rgb

            self._dominant_rgb = _dominant_rgb(self.sprite)
        return self._dominant_rgb


def make_disc_sprite(radius: int, color: tuple[int, int, int]) -> pygame.Surface:
    """Procedural planet sprite: an opaque colored circle on a transparent bg."""
    size = radius * 2
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.circle(surf, (*color, 255), (radius, radius), radius)
    return surf
