"""Camera that follows a target and converts world coords -> screen coords."""

import pygame

from . import config


class Camera:
    def __init__(self, render_size: tuple[int, int]):
        self.render_w, self.render_h = render_size
        self.x = 0.0  # world position of camera center
        self.y = 0.0
        self._zoom_index = config.ZOOM_DEFAULT_INDEX

    @property
    def zoom(self) -> float:
        return config.ZOOM_LEVELS[self._zoom_index]

    @property
    def zoom_index(self) -> int:
        return self._zoom_index

    def zoom_in(self) -> None:
        if self._zoom_index > 0:
            self._zoom_index -= 1

    def zoom_out(self) -> None:
        if self._zoom_index < len(config.ZOOM_LEVELS) - 1:
            self._zoom_index += 1

    def follow(self, target_x: float, target_y: float) -> None:
        self.x = target_x
        self.y = target_y

    def world_to_screen(self, wx: float, wy: float) -> tuple[float, float]:
        """Map a world point onto the final window, applying zoom around the camera center."""
        sx = (wx - self.x) * self.zoom + self.render_w / 2
        sy = (wy - self.y) * self.zoom + self.render_h / 2
        return sx, sy
