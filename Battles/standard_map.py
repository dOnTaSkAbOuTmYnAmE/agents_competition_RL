from world import Environment
from settings import *
import pygame

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60

world = Environment(SCREEN_WIDTH, SCREEN_HEIGHT)


WALL_WIDTH = 2
SPAWN_WIDTH = SPANW_HEIGHT = 150
ENTRANCE_SIZE = 30
ENTRANCE_OFFSET = 60

# Spawn 1
world.add_collision(SPAWN_WIDTH, 0, WALL_WIDTH, ENTRANCE_OFFSET)
world.add_collision(SPAWN_WIDTH, ENTRANCE_OFFSET + ENTRANCE_SIZE, WALL_WIDTH, SPANW_HEIGHT - ENTRANCE_OFFSET - ENTRANCE_SIZE)
world.add_collision(0, SPANW_HEIGHT, ENTRANCE_OFFSET, WALL_WIDTH)
world.add_collision(ENTRANCE_OFFSET + ENTRANCE_SIZE, SPANW_HEIGHT, SPANW_HEIGHT - ENTRANCE_OFFSET - ENTRANCE_SIZE, WALL_WIDTH)

# Spawn 2
world.add_collision(SCREEN_WIDTH - SPAWN_WIDTH, 0, WALL_WIDTH, ENTRANCE_OFFSET)
world.add_collision(SCREEN_WIDTH - SPAWN_WIDTH, ENTRANCE_OFFSET + ENTRANCE_SIZE, WALL_WIDTH, SPAWN_WIDTH - ENTRANCE_OFFSET - ENTRANCE_SIZE)
world.add_collision(SCREEN_WIDTH - SPAWN_WIDTH, SPANW_HEIGHT, SPAWN_WIDTH - ENTRANCE_OFFSET - ENTRANCE_SIZE, WALL_WIDTH)
world.add_collision(SCREEN_WIDTH - ENTRANCE_OFFSET, 
                    SPANW_HEIGHT, 
                    ENTRANCE_OFFSET, WALL_WIDTH)

# Middle point
ENTRAINCE_SIZE = 50



# world.add_collision(550, 350, 250, WALL_WIDTH)


if __name__ == "__main__":
    pygame.init()

    clock = pygame.time.Clock()    
    
    screen = pygame.display.set_mode(
        (SCREEN_WIDTH, SCREEN_HEIGHT)
    )
    
    running = True
    while running:
        # Delta time in seconds.
        dt = clock.tick(FPS) / 1000.0

        # Process events.
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        keys = pygame.key.get_pressed()

        # Update the world.
        world.update(dt, keys)

        # Render everything.
        world.draw(screen)

        pygame.display.flip()

    pygame.quit()

