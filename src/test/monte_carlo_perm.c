#include <stddef.h>
#include <stdint.h>

double mc_perm_test(const double *rets, size_t n, size_t perms, uint64_t seed) {
    if (n < 2 || perms == 0) return 0.0;
    double orig = 0.0;
    for (size_t i = 0; i < n; i++) orig += rets[i];
    size_t better = 0;
    uint64_t s = seed ? seed : 0x123456789abcdefULL;
    for (size_t p = 0; p < perms; p++) {
        double sum = 0.0;
        for (size_t i = 0; i < n; i++) {
            s = s * 6364136223846793005ULL + 1;
            size_t j = (s >> 32) % n;
            sum += rets[j];
        }
        if (sum >= orig) better++;
    }
    return (double)better / (double)perms;
}
