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
        self.flight_mult = config.FLIGHT_MULT_MIN
        self.target = None   # BigSpaceEntity; when set, ship auto-rotates toward it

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

        manual_turn = False
        if keys[pygame.K_a]:
            self.angle -= config.PLAYER_ROT_SPEED * dt
            manual_turn = True
        if keys[pygame.K_d]:
            self.angle += config.PLAYER_ROT_SPEED * dt
            manual_turn = True

        # Flight assist: rotate the nose toward the selected target unless the
        # player is overriding with A/D.
        if self.target is not None and not manual_turn:
            self._turn_toward_target(dt)

        rad = math.radians(self.angle)
        forward_x = math.sin(rad)
        forward_y = -math.cos(rad)

        pressing_w = keys[pygame.K_w]
        pressing_s = keys[pygame.K_s]

        auto_brake = self.target is not None and self._should_auto_brake()

        # flight_mult: W grows it. When W is released it passively decays so
        # that re-pressing W doesn't instantly jump to the previous top speed.
        # S adds an extra shrink on top. Auto-brake suppresses the shrink
        # (so the brake keeps its own reverse-thrust authority).
        if pressing_w and not pressing_s:
            self.flight_mult *= config.FLIGHT_MULT_GROW_PER_SEC ** dt
        elif not auto_brake:
            self.flight_mult /= config.FLIGHT_MULT_DECAY_PER_SEC ** dt
            if pressing_s:
                self.flight_mult /= config.FLIGHT_MULT_SHRINK_PER_SEC ** dt

        self.flight_mult = max(
            config.FLIGHT_MULT_MIN, min(config.FLIGHT_MULT_MAX, self.flight_mult)
        )
        mult = self.flight_mult

        # Thrust — W forward (facing). S brakes toward zero velocity (doesn't
        # reverse). Auto-brake also brakes toward zero. Both clamp on stop.
        self.boosting = pressing_w and not auto_brake
        if pressing_w and not auto_brake:
            self.vx += forward_x * config.PLAYER_ACCEL * mult * dt
            self.vy += forward_y * config.PLAYER_ACCEL * mult * dt
        if pressing_s or auto_brake:
            speed = math.hypot(self.vx, self.vy)
            dv = config.PLAYER_REVERSE_ACCEL * mult * dt
            if speed <= dv:
                self.vx = 0.0
                self.vy = 0.0
                if auto_brake:
                    self.flight_mult = config.FLIGHT_MULT_MIN
                    mult = self.flight_mult
            elif speed > 0:
                self.vx -= (self.vx / speed) * dv
                self.vy -= (self.vy / speed) * dv

        self._speed_cap = config.PLAYER_MAX_SPEED * mult

        if self.target is not None and self._has_arrived_at_target():
            self.target = None

    def update(self, dt: float) -> None:
        if not self.alive:
            self._dead_timer += dt
            self.explosion.update(dt)
            if self._dead_timer >= config.PLAYER_RESPAWN_DELAY:
                self._respawn()
            return

        self.handle_input(dt)

        # Baseline passive drag
        drag = max(0.0, 1.0 - config.PLAYER_LINEAR_DRAG * dt)
        self.vx *= drag
        self.vy *= drag

        # Soft speed cap: when over the cap, apply extra drag rather than
        # snapping. This way releasing high boost decays smoothly.
        speed = math.hypot(self.vx, self.vy)
        if speed > self._speed_cap:
            extra = max(0.0, 1.0 - config.PLAYER_OVERSPEED_DRAG * dt)
            self.vx *= extra
            self.vy *= extra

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
        self.target = None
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

    def _stop_distance(self, t) -> float:
        """Distance-from-target the flight assistant aims to arrive at."""
        return (
            t.landing_radius
            if getattr(t, "landable", False)
            else getattr(t, "collision_radius", 0.0)
        )

    def _should_auto_brake(self) -> bool:
        t = self.target
        if t is None:
            return False
        dx = t.x - self.x
        dy = t.y - self.y
        dist = math.hypot(dx, dy)
        if dist <= 0.0:
            return False
        speed = math.hypot(self.vx, self.vy)
        if speed <= 0.0:
            return False
        remaining = max(0.0, dist - self._stop_distance(t))
        decel = config.PLAYER_REVERSE_ACCEL * self.flight_mult
        if decel <= 0:
            return False
        stop_dist = (speed * speed) / (2.0 * decel)
        return stop_dist * config.FLIGHT_ASSIST_BRAKE_MARGIN >= remaining

    def _has_arrived_at_target(self) -> bool:
        t = self.target
        if t is None:
            return False
        dist = math.hypot(t.x - self.x, t.y - self.y)
        if dist > self._stop_distance(t):
            return False
        speed = math.hypot(self.vx, self.vy)
        return (
            speed <= self._speed_cap * config.FLIGHT_ASSIST_ARRIVED_SPEED_FRAC
            or speed < 0.1
        )

    def _turn_toward_target(self, dt: float) -> None:
        t = self.target
        dx = t.x - self.x
        dy = t.y - self.y
        if dx == 0 and dy == 0:
            return
        # Stop auto-rotating once we're at arrival distance.
        if math.hypot(dx, dy) <= self._stop_distance(t):
            return
        desired = math.degrees(math.atan2(dx, -dy))
        diff = (desired - self.angle + 540) % 360 - 180
        step = config.PLAYER_ROT_SPEED * dt
        if abs(diff) <= step:
            self.angle = desired
        else:
            self.angle += step if diff > 0 else -step

    def apply_sun_damage(
        self, sun_x: float, sun_y: float, sun_radius: float, dt: float
    ) -> None:
        """Ramp damage from SUN_DAMAGE_START_AU to SUN_DAMAGE_LETHAL_AU.

        Instant kill when actually touching the sun sprite.
        """
        if not self.alive:
            return
        dist = math.hypot(self.x - sun_x, self.y - sun_y)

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
