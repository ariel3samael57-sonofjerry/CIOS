#include <stdbool.h>

void pareto_front(const double *sharpe, const double *pf, int n, bool *front) {
    for (int i = 0; i < n; i++) {
        front[i] = true;
        for (int j = 0; j < n; j++) {
            if (i == j) continue;
            if (sharpe[j] >= sharpe[i] && pf[j] >= pf[i]) {
                if (sharpe[j] > sharpe[i] || pf[j] > pf[i]) {
                    front[i] = false;
                    break;
                }
            }
        }
    }
}
