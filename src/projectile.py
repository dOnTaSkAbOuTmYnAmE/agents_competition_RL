import pygame
import torch
import math

from settings import *

BULLET_COLOR = (255, 220, 80)
class Projectile:
    def __init__(
        self,
        x,
        y,
        direction,
        owner,
        speed=500,
        damage=20,
        radius=5
    ):
        self.x = float(x)
        self.y = float(y)

        d_x = direction[0]
        d_y = direction[1]

        mag = math.sqrt(d_x**2 + d_y**2)
        if mag != 0:
            d_x /= mag
            d_y /= mag

        self.direction = (d_x, d_y)
        self.owner = owner

        self.speed = speed
        self.damage = damage
        self.radius = radius

        self.alive = True

    def update(self, dt, environment):
        if not self.alive:
            return

        # Move in the direction in which the bullet was fired.
        self.x += self.direction[0] * self.speed * dt
        self.y += self.direction[1] * self.speed * dt

        # Check environment boundaries.
        if (
            self.x - self.radius < 0
            or self.y - self.radius < 0
            or self.x + self.radius > environment.width
            or self.y + self.radius > environment.height
        ):
            self.alive = False
            return

        # Check obstacle collisions.
        for obstacle in environment.obstacles:
            if environment.circle_rect_collision(
                self.x,
                self.y,
                self.radius,
                obstacle.rect
            ):
                self.alive = False
                return

        # Check character collisions.
        for character in environment.characters:
            # A bullet cannot hit its owner.
            if character.id == self.owner:
                continue

            if not character.alive:
                continue

            dx = character.x - self.x
            dy = character.y - self.y

            distance_squared = dx * dx + dy * dy
            collision_distance = character.radius + self.radius

            if distance_squared <= collision_distance ** 2:
                same_team = character.team == self.owner

                if (not same_team) or environment.friendly_fire:
                    character.take_damage(self.damage, self.owner, environment)

                self.alive = False
                return

    def draw(self, surface):
        try:
            if self.alive:
                pygame.draw.circle(
                    surface,
                    BULLET_COLOR,
                    (round(self.x), round(self.y)),
                    self.radius
                )
        except:
            print(self.direction, self.x, self.y, sep="\n")

    def encode(self):
        return torch.tensor([self.x, self.y, self.direction[0], self.direction[1]], dtype=ENCODE_TYPE)