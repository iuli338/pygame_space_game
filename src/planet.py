"""Simple planet entity: a position, an in-world sprite, and a minimap blip."""

from pathlib import Path

import pygame

from . import config


class Planet:
    def __init__(
        self,
        name: str,
        x: float,
        y: float,
        sprite_path: Path,
        minimap_blip_path: Path,
        collision_radius: float | None = None,
    ):
        self.name = name
        self.x = float(x)
        self.y = float(y)
        self.sprite = pygame.image.load(str(sprite_path)).convert_alpha()
        self.minimap_blip = pygame.image.load(str(minimap_blip_path)).convert_alpha()
        self.thumbnail = pygame.transform.scale(
            self.sprite, (config.HINT_THUMB_SIZE, config.HINT_THUMB_SIZE)
        )
        # Default: half the sprite width (works for circular planet sprites)
        self.collision_radius = (
            collision_radius
            if collision_radius is not None
            else self.sprite.get_width() / 2
        )
