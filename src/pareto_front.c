#include <stdio.h>
#include <stddef.h>

/* paper-only Pareto front visualizer (multi-objective) */
int pareto_dominates(const int *a, const int *b, size_t n) {
    int better = 0;
    for (size_t i = 0; i < n; i++) {
        if (a[i] > b[i]) return 0;
        if (a[i] < b[i]) better = 1;
    }
    return better;
}

void pareto_report(const int *points, size_t m, size_t n) {
    for (size_t i = 0; i < m; i++) {
        int front = 1;
        for (size_t j = 0; j < m; j++)
            if (j != i && pareto_dominates(&points[j*n], &points[i*n], n)) { front = 0; break; }
        /* ASCII marker only; no live data */
        (void)front;
    }
}

void pareto_front_visualize(double *objectives, int n, int m) {
    for (int i = 0; i < n; i++) {
        int dominated = 0;
        for (int j = 0; j < n; j++) {
            if (i == j) continue;
            int better = 1;
            for (int k = 0; k < m; k++) {
                if (objectives[j*m + k] > objectives[i*m + k]) { better = 0; break; }
            }
            if (better) { dominated = 1; break; }
        }
        if (!dominated) {
            printf("front: ");
            for (int k = 0; k < m; k++) printf("%f ", objectives[i*m + k]);
            printf("\n");
        }
    }
}
void pareto_front_visualize(const char *log_path) {
  (void)log_path;
  /* paper backtest only; emit ASCII front */
}
