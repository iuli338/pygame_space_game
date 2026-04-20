"""Second minimap showing a stretched view of the current nearby planet.

Sits directly below the system minimap. The planet sprite is stretched to
fill the map and the player's position is plotted relative to the planet
center (landing_radius → edge of the map).
"""

import math

import pygame

from . import config
from .big_space_entity import BigSpaceEntity
from .minimap import Minimap
from .player import Player


class PlanetMinimap:
    def __init__(self, window_size: tuple[int, int], system_minimap: Minimap):
        self.size = config.MINIMAP_SIZE
        ww, _ = window_size
        ox = system_minimap.screen_pos[0]
        oy = system_minimap.screen_pos[1] + system_minimap.size + config.PLANET_MINIMAP_GAP
        self.screen_pos = (ox, oy)

        self._player_blip = pygame.image.load(
            str(config.MINIMAP_PLAYER_BLIP)
        ).convert_alpha()
        self._label_font = pygame.font.SysFont(None, config.PLANET_MINIMAP_LABEL_SIZE)
        self._time = 0.0

    def update(self, dt: float) -> None:
        self._time += dt

    def _active_planet(
        self, player: Player, planets: list[BigSpaceEntity]
    ) -> BigSpaceEntity | None:
        """Return the landable planet the player is currently over, or None."""
        best = None
        best_d = float("inf")
        for p in planets:
            if not getattr(p, "landable", False):
                continue
            d = math.hypot(player.x - p.x, player.y - p.y)
            if (
                d <= p.landing_radius * config.PLANET_MINIMAP_VISIBLE_MULT
                and d < best_d
            ):
                best = p
                best_d = d
        return best

    def draw(
        self,
        window: pygame.Surface,
        player: Player,
        planets: list[BigSpaceEntity],
    ) -> None:
        planet = self._active_planet(player, planets)
        if planet is None:
            return

        surf = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        # Fill with the stretched planet sprite as the background
        surf.blit(planet.planet_map_surface(self.size), (0, 0))

        # Player blip position relative to planet center. The map shows the
        # planet body, so use collision_radius (the body) as the scale — not
        # landing_radius. That way "on the surface" reads as "map edge."
        half = self.size / 2
        r = planet.collision_radius if planet.collision_radius > 0 else 1.0
        bx = half + (player.x - planet.x) / r * half
        by = half + (player.y - planet.y) / r * half
        # Clamp so the blip stays inside the map as the player leaves the body.
        bx = max(0.0, min(self.size - 1.0, bx))
        by = max(0.0, min(self.size - 1.0, by))

        rotated = pygame.transform.rotate(self._player_blip, -player.angle)
        rect = rotated.get_rect(center=(int(bx), int(by)))
        surf.blit(rotated, rect.topleft)

        # 1px white border
        pygame.draw.rect(
            surf,
            config.MINIMAP_BORDER_COLOR,
            pygame.Rect(0, 0, self.size, self.size),
            width=1,
        )

        # Planet name label, top-center over the map
        label = self._label_font.render(
            planet.name, True, config.PLANET_MINIMAP_LABEL_COLOR
        )
        lrect = label.get_rect(midtop=(self.size // 2, 2))
        surf.blit(label, lrect.topleft)

        window.blit(surf, self.screen_pos)
