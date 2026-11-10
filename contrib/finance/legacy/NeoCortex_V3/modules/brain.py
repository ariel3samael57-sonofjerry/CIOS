import torch
import torch.nn as nn
import numpy as np

class DarwinNetwork(nn.Module):
    def __init__(self, input_dim=20):
        super(DarwinNetwork, self).__init__()
        self.fc = nn.Sequential(
            nn.Linear(input_dim, 128),
            nn.ReLU(),
            nn.Linear(128, 64),
            nn.Linear(64, 3) # Buy, Sell, Neutral
        )

    def forward(self, x): return self.fc(x)

class MarketCortex:
    def __init__(self):
        self.model = DarwinNetwork()
        self.optimizer = torch.optim.Adam(self.model.parameters(), lr=0.001)

    def whale_imbalance(self, order_book):
        bids = sum([b[1] for b in order_book['bids'][:10]])
        asks = sum([a[1] for a in order_book['asks'][:10]])
        return bids / (asks + 1e-9)

    def evolve(self, state, action, reward):
        # Reinforcement Learning step
        state_t = torch.FloatTensor(state)
        reward_t = torch.FloatTensor([reward])
        # simplified backprop logic
        self.optimizer.zero_grad()
        loss = (self.model(state_t).max() - reward_t)**2
        loss.backward()
        self.optimizer.step()
