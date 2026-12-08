#!/usr/bin/env python3
# paper-only CVaR surface for krakenbot evolve reports
import numpy as np
import matplotlib.pyplot as plt
def plot_cvar_surface(mock_fitness):
    # mock only; no live data
    x = np.linspace(0, 1, 20)
    y = np.linspace(0, 1, 20)
    X, Y = np.meshgrid(x, y)
    Z = mock_fitness(X, Y)
    fig = plt.figure()
    ax = fig.add_subplot(111, projection='3d')
    ax.plot_surface(X, Y, Z)
    plt.savefig('cvar_paper.png')
