"""Simple frame-based animation manager."""

import pygame


class Animation:
    def __init__(self, frames: list[pygame.Surface], fps: float, loop: bool = True):
        if not frames:
            raise ValueError("Animation requires at least one frame")
        self.frames = frames
        self.frame_duration = 1.0 / fps
        self.loop = loop
        self._time = 0.0

    def reset(self) -> None:
        self._time = 0.0

    def update(self, dt: float) -> None:
        self._time += dt

    @property
    def current_frame(self) -> pygame.Surface:
        total = self.frame_duration * len(self.frames)
        t = self._time % total if self.loop else min(self._time, total - 1e-6)
        idx = int(t / self.frame_duration) % len(self.frames)
        return self.frames[idx]


class AnimationManager:
    """Holds named animations and tracks the active one."""

    def __init__(self):
        self._animations: dict[str, Animation] = {}
        self._current: str | None = None

    def add(self, name: str, animation: Animation) -> None:
        self._animations[name] = animation
        if self._current is None:
            self._current = name

    def play(self, name: str) -> None:
        if name == self._current:
            return
        if name not in self._animations:
            raise KeyError(f"Unknown animation: {name}")
        self._animations[name].reset()
        self._current = name

    def update(self, dt: float) -> None:
        if self._current is not None:
            self._animations[self._current].update(dt)

    @property
    def frame(self) -> pygame.Surface:
        return self._animations[self._current].current_frame
