"""Sun: a non-landable big space entity that damages ships nearby."""

from pathlib import Path

import pygame

from . import config
from .big_space_entity import BigSpaceEntity


class Sun(BigSpaceEntity):
    landable = False

    def __init__(
        self,
        name: str,
        x: float,
        y: float,
        sprite_path: Path,
        minimap_blip_path: Path,
    ):
        super().__init__(name, x, y, sprite_path, minimap_blip_path)
        target = config.SUN_SPRITE_SCALE
        self.sprite = pygame.transform.scale(self.sprite, (target, target))
        self.collision_radius = target / 2
