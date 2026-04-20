"""Off-screen entity direction hints.

Shows a 32x32 thumbnail + arrow at the nearest screen edge pointing toward
any entity that's currently off-screen. Toggle with F2.
"""

import math

import pygame

from . import config
from .camera import Camera
from .big_space_entity import BigSpaceEntity
from .player import Player


class DirectionHintSystem:
    def __init__(self, window_size: tuple[int, int]):
        self.enabled = config.HINT_ENABLED_BY_DEFAULT
        self.ww, self.wh = window_size
        self._arrow = pygame.image.load(str(config.HINT_ARROW_SPRITE)).convert_alpha()
        self._warning = pygame.image.load(
            str(config.HINT_WARNING_SPRITE)
        ).convert_alpha()
        self._sun_warning_thumb: pygame.Surface | None = (
            pygame.image.load(str(config.SUN_WARNING_THUMB)).convert_alpha()
            if config.SUN_WARNING_THUMB.exists()
            else None
        )
        self._font = pygame.font.SysFont(None, config.HINT_DIST_TEXT_SIZE)
        self._time = 0.0
        self._warning_phase = 0.0  # radians; accumulates at current blink rate

    def update(self, dt: float) -> None:
        self._time += dt

    def toggle(self) -> None:
        self.enabled = not self.enabled

    def _entity_window_pos(
        self, ex: float, ey: float, camera: Camera
    ) -> tuple[float, float]:
        """Where the entity lands on the final window, accounting for zoom.

        The world is drawn on a surface the size of the window, then scaled by
        zoom and centered. So window pos = window_center + (world_pos - camera) * zoom.
        """
        cx, cy = self.ww / 2, self.wh / 2
        wx = cx + (ex - camera.x) * camera.zoom
        wy = cy + (ey - camera.y) * camera.zoom
        return wx, wy

    def _is_on_screen(self, wx: float, wy: float) -> bool:
        m = config.HINT_HIDE_MARGIN
        return -m <= wx <= self.ww + m and -m <= wy <= self.wh + m

    def _edge_point(self, wx: float, wy: float) -> tuple[float, float]:
        """Intersection of the ray (window_center -> entity) with the inset rect."""
        cx, cy = self.ww / 2, self.wh / 2
        inset = config.HINT_EDGE_INSET
        min_x, max_x = inset, self.ww - inset
        min_y, max_y = inset, self.wh - inset

        dx, dy = wx - cx, wy - cy
        if dx == 0 and dy == 0:
            return cx, cy

        # For each boundary, solve t such that cx + t*dx lands on it, keep smallest positive t
        ts = []
        if dx > 0:
            ts.append((max_x - cx) / dx)
        elif dx < 0:
            ts.append((min_x - cx) / dx)
        if dy > 0:
            ts.append((max_y - cy) / dy)
        elif dy < 0:
            ts.append((min_y - cy) / dy)
        t = min(t for t in ts if t > 0)

        # Clamp the resulting point to the inset rectangle just in case
        ex = max(min_x, min(max_x, cx + t * dx))
        ey = max(min_y, min(max_y, cy + t * dy))
        return ex, ey

    def draw(
        self,
        window: pygame.Surface,
        camera: Camera,
        player: Player,
        planets: list[BigSpaceEntity],
        dt: float,
    ) -> None:
        if not self.enabled:
            return

        sun_hint_rect: pygame.Rect | None = None
        for p in planets:
            wx, wy = self._entity_window_pos(p.x, p.y, camera)
            if self._is_on_screen(wx, wy):
                continue

            ex, ey = self._edge_point(wx, wy)
            thumb = p.thumbnail
            rect = thumb.get_rect(center=(int(ex), int(ey)))
            window.blit(thumb, rect.topleft)
            if p.name == "Sun":
                sun_hint_rect = rect

            # Distance label in AU, below the thumbnail
            world_dist = math.hypot(p.x - player.x, p.y - player.y)
            au = world_dist / config.WORLD_UNITS_PER_AU
            label = self._font.render(
                f"{au:.2f} AU", True, config.HINT_DIST_TEXT_COLOR
            )
            lrect = label.get_rect(
                midtop=(rect.centerx, rect.bottom + config.HINT_DIST_TEXT_GAP)
            )
            window.blit(label, lrect.topleft)

            # Arrow sprite rotated to point toward the entity
            dx, dy = wx - ex, wy - ey
            dist = math.hypot(dx, dy)
            if dist == 0:
                continue
            ux, uy = dx / dist, dy / dist
            # Sprite points up by default (angle 0 = up). atan2(ux, -uy) gives
            # the same "0 = up, CW positive" convention the player uses.
            angle_deg = math.degrees(math.atan2(ux, -uy))
            rotated = pygame.transform.rotate(self._arrow, -angle_deg)
            offset = config.HINT_THUMB_SIZE / 2 + config.HINT_ARROW_GAP + rotated.get_height() / 2
            ax = ex + ux * offset
            ay = ey + uy * offset
            arect = rotated.get_rect(center=(int(ax), int(ay)))
            window.blit(rotated, arect.topleft)

        # Sun proximity warning: drawn whether or not the sun thumbnail is shown,
        # so the player always knows danger direction while close.
        sun = next((p for p in planets if p.name == "Sun"), None)
        if sun is not None:
            au = math.hypot(sun.x - player.x, sun.y - player.y) / config.WORLD_UNITS_PER_AU
            if au < config.SUN_WARNING_START_AU:
                self._draw_sun_warning(window, camera, sun, au, sun_hint_rect, dt)

    def _draw_sun_warning(
        self,
        window: pygame.Surface,
        camera: Camera,
        sun: BigSpaceEntity,
        au: float,
        sun_hint_rect: pygame.Rect | None,
        dt: float,
    ) -> None:
        """Blinking warning icon; follows the sun thumbnail if present, or sits
        at the screen edge pointing toward the sun if not."""
        close = config.SUN_DAMAGE_START_AU
        far = config.SUN_WARNING_START_AU
        t = 1.0 - max(0.0, min(1.0, (au - close) / (far - close)))
        hz = (
            config.SUN_WARNING_BLINK_HZ_MIN
            + (config.SUN_WARNING_BLINK_HZ_MAX - config.SUN_WARNING_BLINK_HZ_MIN) * t
        )
        # Integrate phase so the blink stays smooth when hz changes (as the
        # player moves). Multiplying _time by a changing hz retroactively
        # shifts the phase and causes rapid flicker.
        self._warning_phase += math.tau * hz * dt
        on = math.sin(self._warning_phase) >= 0

        if sun_hint_rect is not None:
            # Off-screen hint is already shown; pulse the warning next to it.
            if not on:
                return
            wrect = self._warning.get_rect(
                midleft=(
                    sun_hint_rect.right + config.HINT_WARNING_GAP,
                    sun_hint_rect.centery,
                )
            )
            window.blit(self._warning, wrect.topleft)
            return

        # Sun is on-screen: pin a persistent danger panel to the top-left corner.
        # The thumbnail stays steady; only the warning icon pulses.
        margin = config.HINT_CORNER_MARGIN
        thumb = self._sun_warning_thumb or sun.thumbnail
        trect = thumb.get_rect(topleft=(margin, margin))
        window.blit(thumb, trect.topleft)
        if on:
            wrect = self._warning.get_rect(
                midleft=(trect.right + config.HINT_WARNING_GAP, trect.centery)
            )
            window.blit(self._warning, wrect.topleft)
