#include <stdint.h>

void log_pareto_front(uint32_t *front, uint32_t n) {
    if (!front || n == 0) return;
    for (uint32_t i = 0; i < n; i++) {
        /* paper-only log of objective vector */
        (void)front[i];
    }
}
