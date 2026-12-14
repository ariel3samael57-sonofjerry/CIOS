#include <stdbool.h>

bool pareto_dominates(double sharpe_a, double sortino_a,
                      double sharpe_b, double sortino_b) {
    return (sharpe_a >= sharpe_b && sortino_a >= sortino_b) &&
           (sharpe_a > sharpe_b || sortino_a > sortino_b);
}

int pareto_rank(double sharpe, double sortino,
                const double *sharpes, const double *sortinos, int n) {
    int rank = 0;
    for (int i = 0; i < n; i++) {
        if (pareto_dominates(sharpes[i], sortinos[i], sharpe, sortino))
            rank++;
    }
    return rank;
}
