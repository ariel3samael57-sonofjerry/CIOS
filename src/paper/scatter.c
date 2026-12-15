#include "cios.h"

void paper_scatter_win_payoff(const double *wins, const double *payoffs, size_t n) {
    if (!wins || !payoffs || n == 0) return;
    for (size_t i = 0; i < n; i++) {
        double wr = wins[i];
        double pr = payoffs[i];
        if (wr >= 0.0 && wr <= 1.0 && pr >= 0.0) {
            cios_log("scatter: %f %f\n", wr, pr);
        }
    }
}
