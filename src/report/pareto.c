#include "cios.h"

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
