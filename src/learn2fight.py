import pygame
import torch
import numpy

from environment.world import Environment
from networks.model import CharacterControlModel
from networks.encoder import EntitiesEncoder
from character import Character
from projectile import Projectile

from settings import *

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60

BACKGROUND_COLOR = (35, 40, 45)
OBSTACLE_COLOR = (110, 115, 125)

MAX_STEPS = 500
GAMMA = 0.99
CLIP_EPSILON = 0.2
VALUE_COEF = 0.5
ENTROPY_COEF = 0.01
EPOCHS = 4
ITERATIONS = 10

DRAW = True

def main():
    player = Character(
        x=800,
        y=500,
        radius=CHARACTER_RADIUS,
        speed=CHARACTER_SPEED,
        starting_angle=0,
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



    SELF_FEATURES = player.encode_as_self().shape[-1]
    ALLY_FEATURES = player.encode_as_ally().shape[-1]
    ENEMY_FEATURES = player.encode_as_enemy().shape[-1]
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

    optimizers = [
        torch.optim.AdamW(model.parameters(), lr=0.002) 
        for model in [model1, model2]
    ]
    
    
    for i in range(ITERATIONS):
        pygame.init()

        if DRAW:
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
            y=SCREEN_HEIGHT // 2,
            radius=CHARACTER_RADIUS,
            speed=CHARACTER_SPEED,
            starting_angle=0,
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
            y=SCREEN_HEIGHT // 2,
            radius=CHARACTER_RADIUS,
            speed=CHARACTER_SPEED,
            starting_angle=180,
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

            if DRAW:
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

            with torch.no_grad():

                state = []
                rwds = []
                for model, player, allies, enemies in encode_array:
                    (move, turn, shoot), value = model(player.encode_as_self(), allies, enemies, bullets)

                    move_dist = torch.distributions.Categorical(logits=move)
                    turn_dist = torch.distributions.Categorical(logits=turn)
                    shoot_dist = torch.distributions.Categorical(logits=shoot)

                    move_action = move_dist.sample()
                    turn_action = turn_dist.sample()
                    shoot_action = shoot_dist.sample()

                    old_log_prob = (
                        move_dist.log_prob(move_action)
                        + turn_dist.log_prob(turn_action)
                        + shoot_dist.log_prob(shoot_action)
                    )

                    player.handle_input(
                        [
                            (move_action - 1).item(),
                            (turn_action - 1).item(),
                            (shoot_action - 0.5).item()
                        ],
                        world,
                        dt
                    )

                    reward = 0

                    for hit in hits:
                        if hit[0] == player.id:
                            reward -= 1
                        elif hit[1] == player.id:
                            reward += 1

                        print(f"Agent {hit[1]} hit agent {hit[0]}")

                    rwds.append(reward)
                    
                    state.append({
                        "self": player.encode_as_self().detach().clone(),
                        "allies": allies.detach().clone(),
                        "enemies": enemies.detach().clone(),
                        "bullets": bullets.detach().clone(),

                        "move_action": move_action.detach().clone(),
                        "turn_action": turn_action.detach().clone(),
                        "shoot_action": shoot_action.detach().clone(),

                        "old_log_prob": old_log_prob.detach().clone(),
                        "value": value.detach().clone(),
                    })

                rewards.append(rwds)
                states.append(state)
                

            if DRAW:            
                pygame.display.flip()

        pygame.quit()


        values = torch.tensor([[state["value"] for state in players] for players in states])
        rewards = torch.tensor(rewards)

        returns = torch.zeros_like(rewards)

        for character_ind in range(len(states[0])):
            r = 0
            for i in reversed( range(len(rewards)) ):
                r = rewards[i][character_ind] + GAMMA * r

                returns[i][character_ind] = r

        advantages = torch.tensor(returns) - values

        players = len(states[0])


        for character_ind in range(players):
            model = encode_array[character_ind][0]
            
            for _ in range(EPOCHS):
                total_loss = 0
                
                for state_ind in range( len(states) ):

                    sample = states[state_ind][character_ind]

                    self_state = sample["self"]
                    allies = sample["allies"]
                    enemies = sample["enemies"]
                    bullets = sample["bullets"]

                    move_action = sample["move_action"]
                    turn_action = sample["turn_action"]
                    shoot_action = sample["shoot_action"]

                    old_log_prob = sample["old_log_prob"]
                    advantage = advantages[state_ind][character_ind]
                    target_value = returns[state_ind][character_ind]

                    (move, turn, shoot), value = model(
                        self_state, allies, enemies, bullets
                    )

                    move_dist = torch.distributions.Categorical(logits=move)
                    turn_dist = torch.distributions.Categorical(logits=turn)
                    shoot_dist = torch.distributions.Categorical(logits=shoot)

                    new_log_prob = (
                        move_dist.log_prob(move_action)
                        + turn_dist.log_prob(turn_action)
                        + shoot_dist.log_prob(shoot_action)
                    )

                    entropy = (
                        move_dist.entropy()
                        + turn_dist.entropy()
                        + shoot_dist.entropy()
                    )

                    ratio = torch.exp(new_log_prob - old_log_prob)

                    unclipped = ratio * advantage

                    clipped = torch.clamp(
                        ratio,
                        1 - CLIP_EPSILON,
                        1 + CLIP_EPSILON
                    ) * advantage

                    policy_loss = -torch.min(
                        unclipped, clipped
                    )

                    value_loss = torch.nn.functional.mse_loss(
                        value.squeeze(), target_value
                    )

                    loss = (
                        policy_loss
                        + VALUE_COEF * value_loss
                        + ENTROPY_COEF * entropy
                    )

                    total_loss += loss

                optimizers[character_ind].zero_grad()
                total_loss.backward()

                torch.nn.utils.clip_grad_norm_(
                    model.parameters(), 0.5
                )

                optimizers[character_ind].step()
                        
                                



                

if __name__ == "__main__":
    main()