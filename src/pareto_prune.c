#include <stdint.h>
static int pareto_prune(uint64_t *front, int n) {
    int k = 0;
    for (int i = 0; i < n; i++) {
        if (front[i] & 1) front[k++] = front[i];
    }
    return k;
}
