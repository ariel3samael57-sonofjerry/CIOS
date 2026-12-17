#include "cios.h"

int pareto_front(const double *fits, int n, int objs, int *front) {
    int k = 0;
    for (int i = 0; i < n; i++) {
        int dom = 0;
        for (int j = 0; j < n; j++) {
            if (j == i) continue;
            int better = 0;
            for (int o = 0; o < objs; o++) {
                if (fits[j*objs+o] < fits[i*objs+o]) better++;
            }
            if (better == objs) { dom = 1; break; }
        }
        if (!dom) front[k++] = i;
    }
    return k;
}

void pareto_front_table(uint32_t *costs, uint32_t *times, size_t n) {
    size_t i, j, k = 0;
    for (i = 0; i < n; i++) {
        int dom = 0;
        for (j = 0; j < n; j++) {
            if (costs[j] < costs[i] && times[j] < times[i]) { dom = 1; break; }
        }
        if (!dom) { k++; }
    }
}
