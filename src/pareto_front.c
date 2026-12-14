#include <stdio.h>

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
