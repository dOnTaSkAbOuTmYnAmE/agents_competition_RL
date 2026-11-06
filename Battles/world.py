import math
import pygame

from character import Character

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60

BACKGROUND_COLOR = (35, 40, 45)
OBSTACLE_COLOR = (110, 115, 125)



class Obstacle:
    """
    A rectangular obstacle that blocks characters and bullets.
    """

    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)

    def draw(self, surface):
        pygame.draw.rect(surface, OBSTACLE_COLOR, self.rect)



class Environment:
    """
    Manages the world, characters, bullets, and obstacles.
    """

    def __init__(self, width, height, friendly_fire=False):
        self.width = width
        self.height = height

        self.friendly_fire = friendly_fire

        self.characters = []
        self.bullets = []
        self.obstacles = []

    def add_character(self, character):
        self.characters.append(character)

    def add_obstacle(self, obstacle):
        self.obstacles.append(obstacle)

    def add_collision(self, x, y, width, height):
        """
        Convenience method for adding a rectangular solid.

        Characters cannot pass through it, and bullets
        disappear when they hit it.
        """

        obstacle = Obstacle(x, y, width, height)
        self.add_obstacle(obstacle)

        return obstacle

    @staticmethod
    def circle_rect_collision(cx, cy, radius, rect):
        """
        Test collision between a circle and a rectangle.

        The closest point on the rectangle is found, then
        compared with the circle's radius.
        """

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

        # Draw obstacles.
        for obstacle in self.obstacles:
            obstacle.draw(surface)

        # Draw bullets.
        for bullet in self.bullets:
            bullet.draw(surface)

        # Draw characters.
        for character in self.characters:
            character.draw(surface)

        # Draw the world boundary.
        pygame.draw.rect(
            surface,
            (200, 200, 200),
            (0, 0, self.width, self.height),
            2
        )




def main():
    pygame.init()

    screen = pygame.display.set_mode(
        (SCREEN_WIDTH, SCREEN_HEIGHT)
    )

    pygame.display.set_caption(
        "Top-Down Environment"
    )

    clock = pygame.time.Clock()

    font = pygame.font.Font(None, 28)

    # Create the world.
    world = Environment(
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )

    # Player 1: WASD to move, SPACE to shoot.
    player1 = Character(
        x=150,
        y=150,
        color=(70, 160, 255),
        team=0,
        controls={
            "up": pygame.K_w,
            "down": pygame.K_s,
            "left": pygame.K_a,
            "right": pygame.K_d,
            "shoot": pygame.K_SPACE
        }
    )

    # Player 2: arrow keys to move, RIGHT CTRL to shoot.
    player2 = Character(
        x=800,
        y=500,
        color=(255, 90, 90),
        team=1,
        controls={
            "up": pygame.K_UP,
            "down": pygame.K_DOWN,
            "left": pygame.K_LEFT,
            "right": pygame.K_RIGHT,
            "shoot": pygame.K_RCTRL
        }
    )

    world.add_character(player1)
    world.add_character(player2)

    # Add solid obstacles.
    world.add_collision(350, 100, 40, 250)
    world.add_collision(550, 350, 250, 40)
    world.add_collision(200, 450, 180, 40)

    # Main loop.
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

        # Display health and controls.
        info1 = font.render(
            f"Player 1 HP: {player1.health}",
            True,
            (255, 255, 255)
        )

        info2 = font.render(
            f"Player 2 HP: {player2.health}",
            True,
            (255, 255, 255)
        )

        screen.blit(info1, (10, 10))
        screen.blit(info2, (10, 40))

        if not player1.alive:
            text = font.render(
                "Player 1 defeated!",
                True,
                player1.color
            )
            screen.blit(text, (10, 70))

        if not player2.alive:
            text = font.render(
                "Player 2 defeated!",
                True,
                player2.color
            )
            screen.blit(text, (10, 100))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()