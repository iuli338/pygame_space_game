"""Blue speed bar above the speed HUD numbers.

Fill and tick marks are log-scaled so the 1x → FLIGHT_MULT_MAX range spaces
out evenly. Ticks are placed at each decade (1x, 10x, 100x, …).
"""

import math

import pygame

from . import config
from .player import Player
from .speed_hud import SpeedHUD


class SpeedBar:
    def __init__(self, window_size: tuple[int, int], speed_hud: SpeedHUD):
        self.ww, self.wh = window_size
        self.speed_hud = speed_hud
        self._max_speed = config.PLAYER_MAX_SPEED * config.FLIGHT_MULT_MAX
        self._log_max = math.log10(config.FLIGHT_MULT_MAX)
        self._font = pygame.font.SysFont(None, config.SPEED_BAR_LABEL_SIZE)

        # Ticks at each decade from 1x up to FLIGHT_MULT_MAX (inclusive).
        self._ticks: list[tuple[float, str]] = []
        mult = 1.0
        while mult <= config.FLIGHT_MULT_MAX + 1e-9:
            frac = math.log10(mult) / self._log_max if self._log_max > 0 else 0.0
            self._ticks.append((frac, _format_mult(mult)))
            mult *= 10.0

    def _rect(self) -> pygame.Rect:
        label_h = self._font.get_linesize()
        hud_total = self.speed_hud.total_height()
        bar_bottom = (
            self.wh
            - config.SPEED_HUD_MARGIN_BOTTOM
            - hud_total
            - config.SPEED_BAR_GAP
            - label_h
            - config.SPEED_BAR_LABEL_GAP
        )
        return pygame.Rect(
            (self.ww - config.SPEED_BAR_WIDTH) // 2,
            bar_bottom - config.SPEED_BAR_HEIGHT,
            config.SPEED_BAR_WIDTH,
            config.SPEED_BAR_HEIGHT,
        )

    def top_y(self) -> int:
        """Top edge of the speed bar (for stacking other bars above it)."""
        return self._rect().top

    def draw(self, window: pygame.Surface, player: Player) -> None:
        rect = self._rect()

        # Background
        bg = pygame.Surface(rect.size, pygame.SRCALPHA)
        bg.fill(config.SPEED_BAR_BG_COLOR)
        window.blit(bg, rect.topleft)

        # Fill — log-scaled so each tier visually equal
        speed = math.hypot(player.vx, player.vy)
        mult = max(1.0, speed / config.PLAYER_MAX_SPEED)
        frac = min(1.0, math.log10(mult) / self._log_max) if self._log_max > 0 else 0.0
        if frac > 0:
            inner = rect.inflate(-2, -2)
            inner.width = int(inner.width * frac)
            pygame.draw.rect(window, config.SPEED_BAR_FILL_COLOR, inner)

        # Tier tick marks
        o = config.SPEED_BAR_TICK_OVERSHOOT
        for tick_frac, _ in self._ticks:
            x = rect.left + int(rect.width * tick_frac)
            pygame.draw.line(
                window,
                config.SPEED_BAR_TICK_COLOR,
                (x, rect.top - o),
                (x, rect.bottom + o),
                1,
            )

        # Border
        pygame.draw.rect(window, config.SPEED_BAR_BORDER_COLOR, rect, width=1)

        # Labels under each tick
        label_top = rect.bottom + o + config.SPEED_BAR_LABEL_GAP
        for tick_frac, label in self._ticks:
            x = rect.left + int(rect.width * tick_frac)
            surf = self._font.render(label, True, config.SPEED_BAR_LABEL_COLOR)
            lrect = surf.get_rect(midtop=(x, label_top))
            # Keep labels within the window
            if lrect.left < 2:
                lrect.left = 2
            elif lrect.right > self.ww - 2:
                lrect.right = self.ww - 2
            window.blit(surf, lrect.topleft)


def _format_mult(mult: float) -> str:
    """Compact label, e.g. 10 -> '10x', 100000 -> '100kx'."""
    if mult >= 1000:
        v = mult / 1000
        return f"{int(v)}kx" if v == int(v) else f"{v:.1f}kx"
    return f"{int(mult)}x" if mult == int(mult) else f"{mult:.1f}x"
