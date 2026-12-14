#include <stdio.h>
void log_pareto_front(double *objs, int n, int m) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < m; j++) printf("%f ", objs[i*m+j]);
        printf("\n");
    }
}
