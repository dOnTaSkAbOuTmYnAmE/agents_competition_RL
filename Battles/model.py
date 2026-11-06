import torch

class CharacterControlModel(torch.nn.Module):
    def __init__(self, encoder) -> None:
        super(CharacterControlModel, self).__init__()

        self.encoder = encoder

        self.attention = torch.nn.TransformerEncoder(
            torch.nn.TransformerEncoderLayer(
                d_model=128,
                nhead=4,
                batch_first=True
            ),
            num_layers=2
        )

        self.policy = torch.nn.Sequential(
            torch.nn.Linear(128, 3)
        )

    def forward(self, agent, allies, enemies, bullets):
        enc_x = self.encoder(agent, allies, enemies, bullets)

        att = self.attention(enc_x)

        pol = self.policy(att)

        return pol