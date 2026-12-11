#include <stdio.h>
void pareto_log(double *fit, int n, int m) {
    for (int i = 0; i < n; i++) {
        int dom = 0;
        for (int j = 0; j < n; j++) if (j != i) {
            int better = 1;
            for (int k = 0; k < m; k++) if (fit[j*m+k] > fit[i*m+k]) { better=0; break; }
            if (better) { dom=1; break; }
        }
        if (!dom) printf("front %d\n", i);
    }
}
