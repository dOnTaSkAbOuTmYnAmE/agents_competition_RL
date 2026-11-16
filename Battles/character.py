import pygame
import math
import torch
from enum import IntEnum

from projectile import Projectile

from settings import *

# class EncodeType(IntEnum):
#     Agent = 0
#     Ally = 1


class Character:
    def __init__(
        self,
        x,
        y,
        color,
        controls,
        id,
        radius=20,
        speed=220,
        max_health=100,
        team = 1,
    ):
        self.x = float(x)
        self.y = float(y)

        self.color = color
        self.radius = radius
        self.speed = speed

        self.max_health = max_health
        self.health = max_health

        self.controls = controls

        self.id = id

        # Last movement direction.
        # Defaults to facing down.
        self.direction = (0, 1)

        # Shooting settings.
        self.shoot_cooldown = 0.25
        self.shoot_timer = 0.0
        self.reload_timer = 0.0

        self.max_ammunition = 10
        self.ammunition = self.max_ammunition

        self.bullet_speed = 500
        self.bullet_damage = 20

        self.alive = True

        self.team = team


    def handle_input(self, input, environment, dt):
        if not self.alive:
            return

        dx = input[0]
        dy = input[1]

        length =  math.sqrt(dx**2 + dy**2)

        if length != 0:
            if length > 1:
                length = math.sqrt(dx * dx + dy * dy)

                dx /= length
                dy /= length

            self.direction = (dx, dy)

        self.move(dx * self.speed * dt, 0, environment)
        self.move(0, dy * self.speed * dt, environment)



        self.shoot_timer = max(
            0,
            self.shoot_timer - dt
        )

        if self.reload_timer > 0:
            self.reload_timer -= dt

            if self.reload_timer <= 0:
                self.ammunition = self.max_ammunition

        elif input[2] > 0 and self.shoot_timer <= 0:
            if self.ammunition > 0:
                self.shoot(environment)
                self.ammunition -= 1

            else:
                self.reload_timer = 5.0


    def move(self, dx, dy, environment):
        if not self.alive:
            return

        # Apply movement.
        self.x += dx
        self.y += dy

        # Keep the entire circular character inside the world.
        self.x = max(
            self.radius,
            min(self.x, environment.width - self.radius)
        )

        self.y = max(
            self.radius,
            min(self.y, environment.height - self.radius)
        )

        # Resolve obstacle collisions.
        for obstacle in environment.obstacles:
            if environment.circle_rect_collision(
                self.x,
                self.y,
                self.radius,
                obstacle.rect
            ):
                # Undo horizontal movement.
                if dx != 0:
                    self.x -= dx

                # Undo vertical movement.
                if dy != 0:
                    self.y -= dy

    def shoot(self, environment):
        if not self.alive:
            return

        if self.shoot_timer > 0:
            return

        self.shoot_timer = self.shoot_cooldown

        direction_x, direction_y = self.direction

        # Spawn the bullet just outside the character.
        spawn_distance = self.radius + 6

        bullet_x = self.x + direction_x * spawn_distance
        bullet_y = self.y + direction_y * spawn_distance

        bullet = Projectile(
            x=bullet_x,
            y=bullet_y,
            direction=self.direction,
            owner=self.id,
            speed=self.bullet_speed,
            damage=self.bullet_damage,
            radius=PROJECTILE_RADIUS
        )

        environment.bullets.append(bullet)

    def take_damage(self, damage, damager, environment):
        if not self.alive:
            return

        self.health -= damage

        if self.health <= 0:
            self.health = 0
            self.alive = False

            environment.hit_events.append((self.id, damager, True))
        else:
            environment.hit_events.append((self.id, damager, False))
            

    def draw(self, surface):
        # Draw the character.
        pygame.draw.circle(
            surface,
            self.color,
            (round(self.x), round(self.y)),
            self.radius
        )

        # Draw a line indicating the facing direction.
        direction_x, direction_y = self.direction

        end_x = self.x + direction_x * self.radius
        end_y = self.y + direction_y * self.radius

        pygame.draw.line(
            surface,
            (255, 255, 255),
            (round(self.x), round(self.y)),
            (round(end_x), round(end_y)),
            3
        )

        # Draw the health bar.
        bar_width = self.radius * 2
        bar_height = 5

        bar_x = round(self.x - self.radius)
        bar_y = round(self.y - self.radius - 12)

        pygame.draw.rect(
            surface,
            (180, 40, 40),
            (bar_x, bar_y, bar_width, bar_height)
        )

        health_width = int(
            bar_width * self.health / self.max_health
        )

        if health_width > 0:
            pygame.draw.rect(
                surface,
                (40, 220, 80),
                (bar_x, bar_y, health_width, bar_height)
            )

    def encode_as_self(self):
        return torch.tensor([
                [self.health / self.max_health, 
                 self.ammunition / self.max_ammunition, 
                 self.x, self.y, 
                 self.direction[0], self.direction[1]]
            ], dtype=ENCODE_TYPE)

    def encode_as_ally(self):
        return torch.tensor([self.health / self.max_health, self.ammunition / self.max_ammunition, self.x, self.y, self.direction[0], self.direction[1]], dtype=ENCODE_TYPE)

    def encode_as_enemy(self):
        return torch.tensor([self.x, self.y, self.direction[0], self.direction[1]], dtype=ENCODE_TYPE)