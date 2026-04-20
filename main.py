"""Space cruising game — entry point."""

import sys

import pygame

from src import config, rendering
from src.camera import Camera
from src.direction_hint import DirectionHintSystem
from src.health_bar import HealthBar
from src.minimap import Minimap
from src.planet import Planet
from src.planet_minimap import PlanetMinimap
from src.player import Player
from src.speed_bar import SpeedBar
from src.speed_hud import SpeedHUD
from src.sun import Sun
from src.zoom_bar import ZoomBar


def main() -> None:
    pygame.init()
    pygame.display.set_caption("Space Cruising")
    window = pygame.display.set_mode((config.WINDOW_WIDTH, config.WINDOW_HEIGHT))
    clock = pygame.time.Clock()

    background = rendering.load_background(window.get_size())
    camera = Camera(window.get_size())
    player = Player()
    minimap = Minimap(window.get_size())
    planet_minimap = PlanetMinimap(window.get_size(), minimap)
    hints = DirectionHintSystem(window.get_size())
    health_bar = HealthBar(window.get_size())
    speed_hud = SpeedHUD(window.get_size())
    speed_bar = SpeedBar(window.get_size(), speed_hud)
    zoom_bar = ZoomBar(window.get_size(), speed_bar)
    sun = Sun(
        "Sun",
        *config.SUN_WORLD_POS,
        config.SUN_SPRITE,
        config.SUN_MINIMAP_BLIP,
    )
    planets = [
        Planet(
            "Mercury",
            *config.MERCURY_WORLD_POS,
            color=config.MERCURY_COLOR,
            radius=config.MERCURY_RADIUS,
        ),
        Planet(
            "Venus",
            *config.VENUS_WORLD_POS,
            color=config.VENUS_COLOR,
            radius=config.VENUS_RADIUS,
        ),
        Planet("Earth", *config.EARTH_WORLD_POS, config.PLANET_EARTH_SPRITE),
        Planet("Mars", *config.MARS_WORLD_POS, config.PLANET_MARS_SPRITE),
    ]
    entities = [sun, *planets]
    rendering.prewarm_entity_cache(entities)

    running = True
    while running:
        dt = clock.tick(config.FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS):
                    camera.zoom_in()
                elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    camera.zoom_out()
                elif event.key == pygame.K_F2:
                    hints.toggle()
                elif event.key == pygame.K_x:
                    player.target = None
            elif event.type == pygame.MOUSEWHEEL:
                if event.y > 0:
                    camera.zoom_in()
                elif event.y < 0:
                    camera.zoom_out()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # left click on minimap selects a target
                    picked = minimap.entity_at_window_pos(event.pos, entities)
                    if picked is not None:
                        player.target = picked
                    elif minimap.contains_window_pos(event.pos):
                        # Clicking empty minimap clears the target
                        player.target = None
                elif event.button == 3:  # right click anywhere clears the target
                    player.target = None

        player.update(dt)
        player.apply_sun_damage(sun.x, sun.y, sun.collision_radius, dt)
        camera.follow(player.x, player.y)
        minimap.update(dt)
        planet_minimap.update(dt)
        hints.update(dt)

        closest = min(
            entities,
            key=lambda e: (e.x - player.x) ** 2 + (e.y - player.y) ** 2,
        )
        surface_mode = camera.zoom >= config.SURFACE_MODE_MIN_ZOOM

        if surface_mode:
            # Extreme zoom: skip orbit rings and other entities. Keep the
            # space background so empty pixels read as space, draw the
            # closest planet's nearest pixels as colored squares on top,
            # then the ship.
            rendering.draw_background(window, background)
            rendering.draw_entity(
                window, camera, closest, player, allow_stretched=True
            )
            rendering.draw_player(window, camera, player)
        else:
            rendering.draw_background(window, background)
            for p in planets:
                rendering.draw_orbit_ring(
                    window,
                    camera,
                    (sun.x, sun.y),
                    ((p.x - sun.x) ** 2 + (p.y - sun.y) ** 2) ** 0.5,
                )
            for e in entities:
                rendering.draw_entity(
                    window, camera, e, player, allow_stretched=(e is closest)
                )
            if player.target is not None:
                rendering.draw_target_line(
                    window,
                    camera,
                    (player.x, player.y),
                    (player.target.x, player.target.y),
                )
            rendering.draw_player(window, camera, player)
            hints.draw(window, camera, player, entities, dt)
        minimap.draw(window, player, entities, player.target)
        planet_minimap.draw(window, player, entities)
        health_bar.draw(window, player)
        speed_hud.draw(window, player)
        speed_bar.draw(window, player)
        zoom_bar.draw(window, camera)
        pygame.display.flip()

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
