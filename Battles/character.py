import pygame
import math

from bullet import Bullet

class Character:
    """
    A circular character with movement, shooting, and health.
    """

    def __init__(
        self,
        x,
        y,
        color,
        controls,
        radius=20,
        speed=220,
        max_health=100,
        team = 1
    ):
        self.x = float(x)
        self.y = float(y)

        self.color = color
        self.radius = radius
        self.speed = speed

        self.max_health = max_health
        self.health = max_health

        self.controls = controls

        # Last movement direction.
        # Defaults to facing down.
        self.direction = (0, 1)

        # Shooting settings.
        self.shoot_cooldown = 0.25
        self.shoot_timer = 0.0

        self.bullet_speed = 500
        self.bullet_damage = 20

        self.alive = True

        self.team = team

    def handle_input(self, keys, environment, dt):
        if not self.alive:
            return

        # Determine movement direction.
        dx = 0
        dy = 0

        if keys[self.controls["left"]]:
            dx -= 1

        if keys[self.controls["right"]]:
            dx += 1

        if keys[self.controls["up"]]:
            dy -= 1

        if keys[self.controls["down"]]:
            dy += 1

        # Normalize diagonal movement.
        # This prevents diagonal movement from being faster.
        if dx != 0 or dy != 0:
            length = math.sqrt(dx * dx + dy * dy)

            dx /= length
            dy /= length

            # Update facing direction.
            # If moving diagonally, the bullet will also
            # travel diagonally.
            self.direction = (dx, dy)

        # Move horizontally and vertically separately.
        # This allows sliding along obstacles.
        self.move(dx * self.speed * dt, 0, environment)
        self.move(0, dy * self.speed * dt, environment)

        # Shooting cooldown.
        self.shoot_timer = max(
            0,
            self.shoot_timer - dt
        )

        # Shoot while the fire button is held.
        if keys[self.controls["shoot"]]:
            self.shoot(environment)

    def move(self, dx, dy, environment):
        """
        Move the character while respecting world boundaries
        and obstacles.
        """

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
        """
        Create a bullet in the character's facing direction.
        """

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

        bullet = Bullet(
            x=bullet_x,
            y=bullet_y,
            direction=self.direction,
            owner=self,
            speed=self.bullet_speed,
            damage=self.bullet_damage
        )

        environment.bullets.append(bullet)

    def take_damage(self, damage):
        if not self.alive:
            return

        self.health -= damage

        if self.health <= 0:
            self.health = 0
            self.alive = False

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