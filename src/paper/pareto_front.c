#include <stdint.h>

/* Multi-objective Pareto front for paper fitness (freestanding C11) */
void pareto_front(uint32_t *fits, uint32_t n, uint32_t *front, uint32_t *m) {
    uint32_t k = 0;
    for (uint32_t i = 0; i < n; i++) {
        uint32_t dom = 0;
        for (uint32_t j = 0; j < n; j++) {
            if (fits[j*2] <= fits[i*2] && fits[j*2+1] <= fits[i*2+1] && (fits[j*2] < fits[i*2] || fits[j*2+1] < fits[i*2+1])) {
                dom = 1; break;
            }
        }
        if (!dom) front[k++] = i;
    }
    *m = k;
}
