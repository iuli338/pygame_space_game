"""Planet: a landable big space entity.

Accepts either an image sprite path, or a color + radius for textureless
planets (rendered as a simple colored disc).
"""

from pathlib import Path

from . import config
from .big_space_entity import BigSpaceEntity, make_disc_sprite
from .blip_tint import dominant_hs, tint_blip


class Planet(BigSpaceEntity):
    landable = True

    def __init__(
        self,
        name: str,
        x: float,
        y: float,
        sprite_path: Path | None = None,
        color: tuple[int, int, int] | None = None,
        radius: int | None = None,
        collision_radius: float | None = None,
        landing_radius: float | None = None,
    ):
        if sprite_path is not None:
            sprite = sprite_path  # BigSpaceEntity loads from path
        else:
            if color is None or radius is None:
                raise ValueError(
                    "Planet needs either sprite_path or (color + radius)"
                )
            sprite = make_disc_sprite(radius, color)
        super().__init__(
            name, x, y, sprite, config.PLANET_MINIMAP_BLIP, collision_radius
        )
        self.landing_radius = (
            landing_radius
            if landing_radius is not None
            else self.collision_radius + config.PLANET_LANDING_MARGIN
        )
        hue, sat = dominant_hs(self.sprite)
        if sat > 0.0:
            self.minimap_blip = tint_blip(self.minimap_blip, hue, sat)
