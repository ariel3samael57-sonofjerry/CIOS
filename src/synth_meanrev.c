#include <stdint.h>
static void gen_meanrev(uint64_t *out, int n, double mu, double theta) {
    double x = mu;
    for (int i = 0; i < n; i++) {
        x += theta * (mu - x);
        out[i] = (uint64_t)(x * 1000000.0);
    }
}
