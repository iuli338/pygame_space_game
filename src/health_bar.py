"""Bottom-left health bar for the player."""

import pygame

from . import config
from .player import Player


class HealthBar:
    def __init__(self, window_size: tuple[int, int]):
        ww, wh = window_size
        self.rect = pygame.Rect(
            config.HEALTH_BAR_MARGIN,
            wh - config.HEALTH_BAR_MARGIN - config.HEALTH_BAR_HEIGHT,
            config.HEALTH_BAR_WIDTH,
            config.HEALTH_BAR_HEIGHT,
        )

    def draw(self, window: pygame.Surface, player: Player) -> None:
        ratio = max(0.0, min(1.0, player.hp / config.PLAYER_MAX_HP))

        # Background + border (semi-transparent black)
        bg = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        bg.fill(config.HEALTH_BAR_BG_COLOR)
        window.blit(bg, self.rect.topleft)

        # Fill
        if ratio > 0:
            if ratio > 0.6:
                color = config.HEALTH_BAR_FULL_COLOR
            elif ratio > 0.3:
                color = config.HEALTH_BAR_MID_COLOR
            else:
                color = config.HEALTH_BAR_LOW_COLOR
            inner = self.rect.inflate(-2, -2)
            inner.width = int(inner.width * ratio)
            pygame.draw.rect(window, color, inner)

        # Border
        pygame.draw.rect(window, config.HEALTH_BAR_BORDER_COLOR, self.rect, width=1)
