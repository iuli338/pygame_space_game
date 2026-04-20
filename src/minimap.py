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
from .big_space_entity import BigSpaceEntity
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

    def contains_window_pos(self, window_pos: tuple[int, int]) -> bool:
        """True if `window_pos` is over the minimap surface."""
        x, y = window_pos
        ox, oy = self.screen_pos
        return ox <= x < ox + self.size and oy <= y < oy + self.size

    def entity_at_window_pos(
        self,
        window_pos: tuple[int, int],
        planets: list[BigSpaceEntity],
        pick_radius: int = 6,
    ) -> BigSpaceEntity | None:
        """Return the entity whose blip is closest to a minimap click, if any.

        Uses `pick_radius` as slack so tiny blips are easier to grab.
        """
        if not self.contains_window_pos(window_pos):
            return None
        ox, oy = self.screen_pos
        mx = window_pos[0] - ox
        my = window_pos[1] - oy
        best = None
        best_d = pick_radius + 1
        for p in planets:
            px, py = self._world_to_map(p.x, p.y)
            if not self._in_bounds(px, py, pick_radius):
                continue
            d = math.hypot(mx - px, my - py)
            if d < best_d:
                best_d = d
                best = p
        return best

    def draw(
        self,
        window: pygame.Surface,
        player: Player,
        planets: list[BigSpaceEntity],
        target: BigSpaceEntity | None = None,
    ) -> None:
        surf = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        surf.fill(config.MINIMAP_BG_COLOR)

        # Orbit rings for landable entities (one per planet, centered on the sun)
        cx = cy = self.size / 2
        for planet in planets:
            if not getattr(planet, "landable", False):
                continue
            r_world = math.hypot(planet.x, planet.y)
            r_map = int(r_world * self.scale)
            if r_map <= 0 or r_map > self.size:
                continue
            pygame.draw.circle(
                surf,
                (*config.ORBIT_RING_COLOR, config.ORBIT_RING_ALPHA),
                (int(cx), int(cy)),
                r_map,
                width=1,
            )

        # Planets (each uses its own blip texture — sun included)
        for planet in planets:
            px, py = self._world_to_map(planet.x, planet.y)
            if self._in_bounds(px, py, max(planet.minimap_blip.get_size())):
                rect = planet.minimap_blip.get_rect(center=(int(px), int(py)))
                surf.blit(planet.minimap_blip, rect.topleft)
                if planet is target:
                    pygame.draw.circle(
                        surf,
                        config.TARGET_RING_COLOR,
                        (int(px), int(py)),
                        config.TARGET_MINIMAP_RING_RADIUS,
                        width=config.TARGET_RING_WIDTH,
                    )

        # Line from player to selected target (drawn under the player blip).
        if target is not None:
            plx, ply = self._world_to_map(player.x, player.y)
            tx, ty = self._world_to_map(target.x, target.y)
            pygame.draw.line(
                surf,
                config.TARGET_LINE_COLOR,
                (plx, ply),
                (tx, ty),
                config.TARGET_LINE_WIDTH_MINIMAP,
            )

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
