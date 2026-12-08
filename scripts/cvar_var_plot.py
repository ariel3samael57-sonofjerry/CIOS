import numpy as np
import matplotlib.pyplot as plt
def plot_cvar_var(r):
    v = np.percentile(r, 5)
    c = r[r <= v].mean()
    plt.plot([v, c])
    plt.savefig('cvar_var.png')
