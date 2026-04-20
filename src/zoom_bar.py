"""Zoom bar with ticks/labels per zoom level.

Log-scaled so the 4+ orders-of-magnitude ladder spaces out evenly. Sits
above the speed bar.
"""

import math

import pygame

from . import config
from .camera import Camera
from .speed_bar import SpeedBar


class ZoomBar:
    def __init__(self, window_size: tuple[int, int], speed_bar: SpeedBar):
        self.ww, self.wh = window_size
        self.speed_bar = speed_bar
        self._font = pygame.font.SysFont(None, config.ZOOM_BAR_LABEL_SIZE)

        zooms = config.ZOOM_LEVELS
        self._log_min = math.log10(min(zooms))
        self._log_span = math.log10(max(zooms)) - self._log_min

        # (fraction_along_bar, label) per zoom level. Lowest zoom (max zoom-out)
        # is at the left; highest zoom (most zoomed-in) is at the right.
        self._ticks: list[tuple[float, str]] = []
        for z in sorted(zooms):
            frac = (
                (math.log10(z) - self._log_min) / self._log_span
                if self._log_span > 0
                else 0.0
            )
            self._ticks.append((frac, _format_zoom(z)))

    def _current_fraction(self, camera: Camera) -> float:
        if self._log_span <= 0:
            return 0.0
        return (math.log10(camera.zoom) - self._log_min) / self._log_span

    def draw(self, window: pygame.Surface, camera: Camera) -> None:
        label_h = self._font.get_linesize()
        # Position above the speed bar block (bar + its labels).
        speed_block_top = self.speed_bar.top_y()
        bar_bottom = speed_block_top - config.ZOOM_BAR_GAP - label_h - config.ZOOM_BAR_LABEL_GAP
        rect = pygame.Rect(
            (self.ww - config.ZOOM_BAR_WIDTH) // 2,
            bar_bottom - config.ZOOM_BAR_HEIGHT,
            config.ZOOM_BAR_WIDTH,
            config.ZOOM_BAR_HEIGHT,
        )

        # Background
        bg = pygame.Surface(rect.size, pygame.SRCALPHA)
        bg.fill(config.ZOOM_BAR_BG_COLOR)
        window.blit(bg, rect.topleft)

        # Fill up to current zoom position
        frac = max(0.0, min(1.0, self._current_fraction(camera)))
        if frac > 0:
            inner = rect.inflate(-2, -2)
            inner.width = int(inner.width * frac)
            pygame.draw.rect(window, config.ZOOM_BAR_FILL_COLOR, inner)

        # Ticks
        o = config.ZOOM_BAR_TICK_OVERSHOOT
        for tick_frac, _ in self._ticks:
            x = rect.left + int(rect.width * tick_frac)
            pygame.draw.line(
                window,
                config.ZOOM_BAR_TICK_COLOR,
                (x, rect.top - o),
                (x, rect.bottom + o),
                1,
            )

        # Border
        pygame.draw.rect(window, config.ZOOM_BAR_BORDER_COLOR, rect, width=1)

        # Labels
        label_top = rect.bottom + o + config.ZOOM_BAR_LABEL_GAP
        for tick_frac, label in self._ticks:
            x = rect.left + int(rect.width * tick_frac)
            surf = self._font.render(label, True, config.ZOOM_BAR_LABEL_COLOR)
            lrect = surf.get_rect(midtop=(x, label_top))
            if lrect.left < 2:
                lrect.left = 2
            elif lrect.right > self.ww - 2:
                lrect.right = self.ww - 2
            window.blit(surf, lrect.topleft)


def _format_zoom(z: float) -> str:
    """Compact zoom label: 100000 -> '100k', 0.003 -> '.003'."""
    if z >= 1000:
        v = z / 1000
        return f"{int(v)}k" if v == int(v) else f"{v:.1f}k"
    if z >= 1:
        return f"{int(z)}" if z == int(z) else f"{z:g}"
    # Drop leading zero for sub-1 zooms, keeps labels compact
    s = f"{z:g}"
    return s.lstrip("0") if s.startswith("0.") else s
