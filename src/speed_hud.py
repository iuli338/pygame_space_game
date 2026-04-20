"""Bottom-center speed readout: km/h, AU/s, ly/y."""

import math

import pygame

from . import config
from .player import Player


class SpeedHUD:
    def __init__(self, window_size: tuple[int, int]):
        self.ww, self.wh = window_size
        self._font = pygame.font.SysFont(None, config.SPEED_HUD_FONT_SIZE)
        line_h = self._font.get_linesize()
        self._total_height = line_h * 3 + config.SPEED_HUD_LINE_SPACING * 2

    def total_height(self) -> int:
        return self._total_height

    def draw(self, window: pygame.Surface, player: Player) -> None:
        px_per_sec = math.hypot(player.vx, player.vy)
        km_per_sec = px_per_sec * config.KM_PER_WORLD_UNIT
        km_per_hour = km_per_sec * 3600.0
        au_per_sec = px_per_sec / config.WORLD_UNITS_PER_AU
        # ly/y is the same as fraction of light speed
        ly_per_year = km_per_sec / config.LIGHT_SPEED_KMS

        lines = [
            f"{km_per_hour:>14,.0f} km/h",
            f"{au_per_sec:>14.4f} AU/s",
            f"{ly_per_year:>14.4f} ly/y",
        ]

        labels = [
            self._font.render(t, True, config.SPEED_HUD_TEXT_COLOR) for t in lines
        ]
        total_h = sum(l.get_height() for l in labels) + config.SPEED_HUD_LINE_SPACING * (
            len(labels) - 1
        )
        y = self.wh - config.SPEED_HUD_MARGIN_BOTTOM - total_h
        for label in labels:
            rect = label.get_rect(midtop=(self.ww // 2, y))
            window.blit(label, rect.topleft)
            y += label.get_height() + config.SPEED_HUD_LINE_SPACING
