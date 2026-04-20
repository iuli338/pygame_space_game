"""Space cruising game — entry point."""

import sys

import pygame

from src import config, rendering
from src.camera import Camera
from src.direction_hint import DirectionHintSystem
from src.health_bar import HealthBar
from src.minimap import Minimap
from src.planet import Planet
from src.player import Player


def main() -> None:
    pygame.init()
    pygame.display.set_caption("Space Cruising")
    window = pygame.display.set_mode((config.WINDOW_WIDTH, config.WINDOW_HEIGHT))
    world_surface = pygame.Surface(window.get_size(), pygame.SRCALPHA)
    clock = pygame.time.Clock()

    background = rendering.load_background(window.get_size())
    camera = Camera(window.get_size())
    player = Player()
    minimap = Minimap(window.get_size())
    hints = DirectionHintSystem(window.get_size())
    health_bar = HealthBar(window.get_size())
    sun = Planet(
        "Sun",
        *config.SUN_WORLD_POS,
        config.SUN_SPRITE,
        config.SUN_MINIMAP_BLIP,
    )
    planets = [
        sun,
        Planet(
            "Earth",
            *config.EARTH_WORLD_POS,
            config.PLANET_EARTH_SPRITE,
            config.EARTH_MINIMAP_BLIP,
        ),
    ]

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

        player.update(dt)
        player.apply_sun_damage(sun.x, sun.y, sun.collision_radius, dt)
        camera.follow(player.x, player.y)
        minimap.update(dt)
        hints.update(dt)

        rendering.draw_background(window, background)
        world_surface.fill((0, 0, 0, 0))
        for planet in planets:
            rendering.draw_planet(world_surface, camera, planet)
        rendering.draw_player(world_surface, camera, player)
        rendering.present_world(window, world_surface, camera.zoom)
        hints.draw(window, camera, player, planets)
        minimap.draw(window, player, planets)
        health_bar.draw(window, player)
        pygame.display.flip()

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
