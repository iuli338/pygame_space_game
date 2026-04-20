"""Minimap anchored to the top-right corner.

Coordinate system:
- World (0, 0) is the sun, shown in the center of the minimap.
- The minimap covers MINIMAP_WORLD_SPAN world units edge-to-edge.
- The map itself does NOT rotate. The player's blip sprite is rotated to
  match the player's facing.
"""

import math

import pygame

from . import config
from .planet import Planet
from .player import Player


class Minimap:
    def __init__(self, window_size: tuple[int, int]):
        self.size = config.MINIMAP_SIZE
        ww, _ = window_size
        self.screen_pos = (
            ww - config.MINIMAP_MARGIN - self.size,
            config.MINIMAP_MARGIN,
        )
        self.scale = self.size / config.MINIMAP_WORLD_SPAN  # world -> map px
        self._time = 0.0

        self._player_blip = pygame.image.load(
            str(config.MINIMAP_PLAYER_BLIP)
        ).convert_alpha()

    def update(self, dt: float) -> None:
        self._time += dt

    def _world_to_map(self, wx: float, wy: float) -> tuple[float, float]:
        """Convert world coords to minimap pixel coords (top-left origin of the map).

        Sun (world 0,0) sits at map center. No rotation is applied.
        """
        mx = self.size / 2 + wx * self.scale
        my = self.size / 2 + wy * self.scale
        return mx, my

    def _in_bounds(self, mx: float, my: float, margin: int = 0) -> bool:
        return -margin <= mx < self.size + margin and -margin <= my < self.size + margin

    def draw(
        self,
        window: pygame.Surface,
        player: Player,
        planets: list[Planet],
    ) -> None:
        surf = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        surf.fill(config.MINIMAP_BG_COLOR)

        # Planets (each uses its own blip texture — sun included)
        for planet in planets:
            px, py = self._world_to_map(planet.x, planet.y)
            if self._in_bounds(px, py, max(planet.minimap_blip.get_size())):
                rect = planet.minimap_blip.get_rect(center=(int(px), int(py)))
                surf.blit(planet.minimap_blip, rect.topleft)

        # Blinking player blip — rotated to match player facing
        on = (math.sin(self._time * math.tau * config.MINIMAP_PLAYER_BLINK_HZ) >= 0)
        if on:
            plx, ply = self._world_to_map(player.x, player.y)
            rotated = pygame.transform.rotate(self._player_blip, -player.angle)
            if self._in_bounds(plx, ply, max(rotated.get_size())):
                rect = rotated.get_rect(center=(int(plx), int(ply)))
                surf.blit(rotated, rect.topleft)

        # 1px white border
        pygame.draw.rect(
            surf,
            config.MINIMAP_BORDER_COLOR,
            pygame.Rect(0, 0, self.size, self.size),
            width=1,
        )

        window.blit(surf, self.screen_pos)
