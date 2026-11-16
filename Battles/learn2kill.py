import pygame
import torch
import numpy

from world import Environment
from model import CharacterControlModel
from encoder import EntitiesEncoder
from character import Character
from projectile import Projectile

from settings import *

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60

BACKGROUND_COLOR = (35, 40, 45)
OBSTACLE_COLOR = (110, 115, 125)

MAX_STEPS = 500


def main():
    pygame.init()

    screen = pygame.display.set_mode(
        (SCREEN_WIDTH, SCREEN_HEIGHT)
    )
    
    states = []
    rewards = []

    pygame.display.set_caption(
        "Top-Down Environment"
    )

    clock = pygame.time.Clock()

    world = Environment(
        SCREEN_WIDTH,
        SCREEN_HEIGHT
    )


    player1 = Character(
        x=150,
        y=150,
        radius=CHARACTER_RADIUS,
        speed=CHARACTER_SPEED,
        color=(70, 160, 255),
        team=0,
        id=0,
        controls={
            "up": pygame.K_w,
            "down": pygame.K_s,
            "left": pygame.K_a,
            "right": pygame.K_d,
            "shoot": pygame.K_SPACE
        }
    )

    player2 = Character(
        x=800,
        y=500,
        radius=CHARACTER_RADIUS,
        speed=CHARACTER_SPEED,
        color=(255, 90, 90),
        team=1,
        id=1,
        controls={
            "up": pygame.K_UP,
            "down": pygame.K_DOWN,
            "left": pygame.K_LEFT,
            "right": pygame.K_RIGHT,
            "shoot": pygame.K_RCTRL
        }
    )



    SELF_FEATURES = player1.encode_as_self().shape[-1]
    ALLY_FEATURES = player1.encode_as_ally().shape[-1]
    ENEMY_FEATURES = player1.encode_as_enemy().shape[-1]
    BULLET_FEATURES = 4

    model1 = CharacterControlModel( EntitiesEncoder(
        SELF_FEATURES, 
        ALLY_FEATURES, 
        ENEMY_FEATURES, 
        BULLET_FEATURES, 
        64) )
    
    model2 = CharacterControlModel( EntitiesEncoder(
        SELF_FEATURES, 
        ALLY_FEATURES, 
        ENEMY_FEATURES, 
        BULLET_FEATURES, 
        64))


    world.add_character(player1)
    world.add_character(player2)
    
    
    team_1_encode_enemy = torch.zeros([1, ENEMY_FEATURES])
    team_2_encode_enemy = torch.zeros([1, ENEMY_FEATURES])

    team_1_encode_allies = torch.zeros([1, ALLY_FEATURES])
    team_2_encode_allies = torch.zeros([1, ALLY_FEATURES])

    running = True
    steps = 0

    encode_array = [(model1, player1, team_1_encode_allies, team_1_encode_enemy), 
                    (model2, player2, team_2_encode_allies, team_2_encode_enemy)]

    while running and steps < MAX_STEPS:
        steps += 1
        dt = clock.tick(FPS) / 1000.0


        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

        keys = pygame.key.get_pressed()

        world.update(dt, keys)

        world.draw(screen)

        if not player1.alive:
            print(f"Player 1 killed")
            running = False
            # break

        if not player2.alive:
            print(f"Player 2 killed")
            running = False
            # break

        team_1_encode_enemy[0] = player2.encode_as_enemy()
        team_2_encode_enemy[0] = player1.encode_as_enemy()

        # states.append( encode_array.copy() )

        if len(world.bullets) > 0:
            bullets = torch.stack([bullet.encode() for bullet in world.bullets])
        else:
            bullets = torch.zeros([1, 4], dtype=ENCODE_TYPE)

        hits = world.get_hits()

        with torch.inference_mode():

            state = []
            rwds = []
            for model, player, allies, enemies in encode_array:
                move_dist, shoot_dist = model(player.encode_as_self(), allies, enemies, bullets)

                move_action = move_dist.sample()
                shoot_action = shoot_dist.sample()

                move_action = torch.tanh(move_action)

                move_action_np = move_action.numpy()
                shoot_action_np = shoot_action.numpy()

                player.handle_input( [move_action_np[0], move_action_np[1], shoot_action_np[0]], world, dt)

                reward = 0

                for hit in hits:
                    if hit[0] == player.id:
                        reward -= 1
                    elif hits[1] == player.id:
                        reward += 1

                rwds.append(reward)
                
                state.append([player.encode_as_self(), allies, enemies, bullets, 
                              move_action_np.copy(), move_dist.log_prob(move_action), 
                              shoot_action_np.copy(), shoot_dist.log_prob(shoot_action)
                              ])

            rewards.append(rwds)
            states.append(state)
        
        pygame.display.flip()

    pygame.quit()

    for state_ind in range(1):
        for character_ind in range(len(states[state_ind])):
            character = states[state_ind][character_ind]
            reward = rewards[state_ind][character_ind]
             
            self_state, allies, enemies, bullets, move_action, move_prob, shoot_action, shoot_prob = character
            move_dist, shoot_dist = model1(self_state.clone(), allies.clone(), enemies.clone(), bullets.clone())
    
            #     move_dist, shoot_dist = model(player.encode_as_self(), allies, enemies, bullets)

            # move_action = move_dist.sample()
            # shoot_action = shoot_dist.sample().numpy()

            # move_action = torch.tanh(move_action).numpy()

            # print(move_dist.sample)


if __name__ == "__main__":
    main()