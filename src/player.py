"""Player spaceship: input, smooth movement, animation state."""

import math

import pygame

from . import config
from .animation import Animation, AnimationManager


class Player:
    def __init__(self, spawn: tuple[float, float] = config.PLAYER_SPAWN_POS):
        self.x = float(spawn[0])
        self.y = float(spawn[1])
        self.vx = 0.0
        self.vy = 0.0
        self.angle = 0.0  # degrees, 0 = up, clockwise positive
        self.boosting = False
        self._speed_cap = config.PLAYER_MAX_SPEED

        self.hp = config.PLAYER_MAX_HP
        self.damage_intensity = 0.0  # 0..1, used for visual tint

        idle = pygame.image.load(str(config.PLAYER_IDLE_SPRITE)).convert_alpha()
        boost_frames = [
            pygame.image.load(str(p)).convert_alpha() for p in config.PLAYER_BOOST_FRAMES
        ]
        self.animations = AnimationManager()
        self.animations.add("idle", Animation([idle], fps=1.0))
        self.animations.add("boost", Animation(boost_frames, fps=config.BOOST_ANIM_FPS))
        self.animations.play("idle")

        # Death / respawn
        self.alive = True
        self._dead_timer = 0.0
        self.melted = False  # True when death was from touching the sun sprite
        explosion_frames = [
            pygame.image.load(str(p)).convert_alpha()
            for p in config.PLAYER_EXPLOSION_FRAMES
        ]
        exp_fps = len(explosion_frames) / config.PLAYER_EXPLOSION_DURATION
        self.explosion = Animation(explosion_frames, fps=exp_fps, loop=False)

    def handle_input(self, dt: float) -> None:
        if not self.alive:
            return
        keys = pygame.key.get_pressed()

        if keys[pygame.K_a]:
            self.angle -= config.PLAYER_ROT_SPEED * dt
        if keys[pygame.K_d]:
            self.angle += config.PLAYER_ROT_SPEED * dt

        rad = math.radians(self.angle)
        forward_x = math.sin(rad)
        forward_y = -math.cos(rad)

        shift = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
        mult = config.PLAYER_BOOST_MULT if shift else 1.0

        self.boosting = keys[pygame.K_w]
        if self.boosting:
            self.vx += forward_x * config.PLAYER_ACCEL * mult * dt
            self.vy += forward_y * config.PLAYER_ACCEL * mult * dt
        if keys[pygame.K_s]:
            self.vx -= forward_x * config.PLAYER_REVERSE_ACCEL * mult * dt
            self.vy -= forward_y * config.PLAYER_REVERSE_ACCEL * mult * dt

        self._speed_cap = config.PLAYER_MAX_SPEED * mult

    def update(self, dt: float) -> None:
        if not self.alive:
            self._dead_timer += dt
            self.explosion.update(dt)
            if self._dead_timer >= config.PLAYER_RESPAWN_DELAY:
                self._respawn()
            return

        self.handle_input(dt)

        drag = max(0.0, 1.0 - config.PLAYER_LINEAR_DRAG * dt)
        self.vx *= drag
        self.vy *= drag

        speed = math.hypot(self.vx, self.vy)
        if speed > self._speed_cap:
            k = self._speed_cap / speed
            self.vx *= k
            self.vy *= k

        self.x += self.vx * dt
        self.y += self.vy * dt

        self.animations.play("boost" if self.boosting else "idle")
        self.animations.update(dt)

    def _die(self) -> None:
        self.alive = False
        self._dead_timer = 0.0
        self.hp = 0.0
        self.vx = 0.0
        self.vy = 0.0
        self.boosting = False
        self.explosion.reset()

    def _respawn(self) -> None:
        self.x = float(config.PLAYER_SPAWN_POS[0])
        self.y = float(config.PLAYER_SPAWN_POS[1])
        self.vx = 0.0
        self.vy = 0.0
        self.angle = 0.0
        self.hp = config.PLAYER_MAX_HP
        self.damage_intensity = 0.0
        self.alive = True
        self._dead_timer = 0.0
        self.melted = False
        self.animations.play("idle")

    def apply_sun_damage(
        self, sun_x: float, sun_y: float, sun_radius: float, dt: float
    ) -> None:
        """Ramp damage from SUN_DAMAGE_START_AU to SUN_DAMAGE_LETHAL_AU.

        Also kills instantly if the ship actually touches the sun sprite.
        """
        if not self.alive:
            return
        dist = math.hypot(self.x - sun_x, self.y - sun_y)

        # Hard collision: player sprite touching the sun
        player_radius = config.SPRITE_SIZE / 2
        if dist <= sun_radius + player_radius:
            self.damage_intensity = 1.0
            self._die()
            self.melted = True
            return

        dist_au = dist / config.WORLD_UNITS_PER_AU
        if dist_au <= config.SUN_DAMAGE_LETHAL_AU:
            self.damage_intensity = 1.0
            self._die()
            return
        if dist_au >= config.SUN_DAMAGE_START_AU:
            self.damage_intensity = 0.0
            return

        # Linear ramp: 0 at START, 1 at LETHAL
        span = config.SUN_DAMAGE_START_AU - config.SUN_DAMAGE_LETHAL_AU
        intensity = (config.SUN_DAMAGE_START_AU - dist_au) / span
        self.damage_intensity = max(0.0, min(1.0, intensity))
        self.hp = max(0.0, self.hp - intensity * config.SUN_DAMAGE_MAX_DPS * dt)
        if self.hp <= 0.0:
            self._die()

    @property
    def frame(self) -> pygame.Surface:
        return self.animations.frame

    @property
    def explosion_active(self) -> bool:
        return not self.alive and self._dead_timer < config.PLAYER_EXPLOSION_DURATION
