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

        self.value = torch.nn.Sequential(
            torch.nn.Linear(out_size, 1)
        )

        self.movement = torch.nn.Linear(out_size, 3)
        self.turning = torch.nn.Linear(out_size, 3)

        self.shooting = torch.nn.Linear(out_size, 2)



    def forward(self, agent, allies, enemies, bullets):
        enc_x = self.encoder(agent, allies, enemies, bullets)

        att = self.attention(enc_x).mean(dim = 0)

        move = self.movement(att)
        turning = self.turning(att)
        shoot = self.shooting(att)

        val = self.value(att)

        return (move, turning, shoot), val