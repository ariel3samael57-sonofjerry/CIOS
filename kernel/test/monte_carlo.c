#include "cios.h"

int monte_carlo_robustness(const feed_t *hist, size_t n, model_chain_t chain) {
    if (!hist || n == 0) return -1;
    /* paper-only walk-forward Monte Carlo using testnet feeds */
    for (size_t i = 0; i < n; i++) {
        if (hist[i].live) return -2; /* reject any non-paper */
    }
    return cios_model_run(chain, hist, n);
}
