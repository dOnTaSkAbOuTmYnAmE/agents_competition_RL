import torch

class EntitiesEncoder(torch.nn.Module):
    def __init__(self, agent_features, ally_features, enemy_features, bullet_features, out_features):
        super(EntitiesEncoder, self).__init__()

        self.agent_encoder = torch.nn.Linear(agent_features, out_features)

        self.ally_encoder = torch.nn.Linear(ally_features, out_features)

        self.enemy_encoder = torch.nn.Linear(enemy_features, out_features)

        self.bullet_encoder = torch.nn.Linear(bullet_features, out_features)

        self.out_features = out_features


    def forward(self, agent,  allies, enemies, bullets):
        agent_token = self.agent_encoder(agent)
        ally_tokens = self.ally_encoder(allies)
        enemy_tokens = self.enemy_encoder(enemies)
        bullet_tokens = self.bullet_encoder(bullets)

        tokens = torch.cat([
            agent_token, ally_tokens, enemy_tokens, bullet_tokens
        ], dim=0)

        return tokens