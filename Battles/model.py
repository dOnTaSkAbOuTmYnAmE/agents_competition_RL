import torch

class CharacterControlModel(torch.nn.Module):
    def __init__(self, encoder) -> None:
        super(CharacterControlModel, self).__init__()

        self.encoder = encoder

        out_size = encoder.out_features

        self.attention = torch.nn.TransformerEncoder(
            torch.nn.TransformerEncoderLayer(
                d_model=out_size,
                nhead=2,
                batch_first=True
            ),
            num_layers=2
        )

        # self.policy = torch.nn.Sequential(
        #     torch.nn.Linear(encoder.out_features, 3)
        # )

        self.movement = torch.nn.Linear(out_size, 2)
        self.movement_log_std = torch.nn.Parameter(torch.zeros(2))

        self.shooting = torch.nn.Linear(out_size, 1)
        self.shooting_log_std = torch.nn.Parameter(torch.zeros(1))


    def forward(self, agent, allies, enemies, bullets):
        enc_x = self.encoder(agent, allies, enemies, bullets)

        # print(enc_x.shape)
        # exit()

        att = self.attention(enc_x).mean(dim = 0)

        # pol = self.policy(att.mean(dim = 0))
        move = self.movement(att)
        shoot = self.shooting(att)

        return (torch.distributions.Normal(move, self.movement_log_std.exp().expand_as(move)),
                torch.distributions.Normal(shoot, self.shooting_log_std.exp().expand_as(shoot)))