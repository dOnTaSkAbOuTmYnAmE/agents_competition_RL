import math
import pygame

from character import Character
from settings import *

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60

BACKGROUND_COLOR = (35, 40, 45)
OBSTACLE_COLOR = (110, 115, 125)



class Obstacle:
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)

    def draw(self, surface):
        pygame.draw.rect(surface, OBSTACLE_COLOR, self.rect)



class Environment:
    def __init__(self, width, height, friendly_fire=False):
        self.width = width
        self.height = height

        self.friendly_fire = friendly_fire

        self.characters = []
        self.bullets = []
        self.obstacles = []

        self.hit_events = []

    def add_character(self, character):
        self.characters.append(character)

    def add_obstacle(self, obstacle):
        self.obstacles.append(obstacle)

    def add_collision(self, x, y, width, height):
        obstacle = Obstacle(x, y, width, height)
        self.add_obstacle(obstacle)

        return obstacle


    @staticmethod
    def circle_rect_collision(cx, cy, radius, rect):
        closest_x = max(
            rect.left,
            min(cx, rect.right)
        )

        closest_y = max(
            rect.top,
            min(cy, rect.bottom)
        )

        dx = cx - closest_x
        dy = cy - closest_y

        return dx * dx + dy * dy <= radius * radius

    def update(self, dt, keys):
        # Update character input and movement.
        for character in self.characters:
            character.handle_input(
                keys,
                self,
                dt
            )

        # Update bullets.
        for bullet in self.bullets:
            bullet.update(dt, self)

        # Remove bullets that have hit something.
        self.bullets = [
            bullet
            for bullet in self.bullets
            if bullet.alive
        ]

    def draw(self, surface):
        surface.fill(BACKGROUND_COLOR)

        for obstacle in self.obstacles:
            obstacle.draw(surface)

        for bullet in self.bullets:
            bullet.draw(surface)

        for character in self.characters:
            character.draw(surface)

        pygame.draw.rect(
            surface,
            (200, 200, 200),
            (0, 0, self.width, self.height),
            2
        )

    def get_hits(self):
        hits = self.hit_events.copy()

        self.hit_events.clear()

        return hits