#include <stdint.h>

int mo_elitism(const uint32_t *scores, int n, int k, int *out) {
    if (n < k || k <= 0) return 0;
    for (int i = 0; i < k; i++) {
        int best = i;
        for (int j = i + 1; j < n; j++)
            if (scores[j] > scores[best]) best = j;
        out[i] = best;
    }
    return k;
}
