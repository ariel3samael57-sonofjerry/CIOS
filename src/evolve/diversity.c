#include <stddef.h>

double pop_diversity(const unsigned char *pop, size_t n, size_t len) {
    if (n < 2 || len == 0) return 0.0;
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) {
        for (size_t j = i + 1; j < n; j++) {
            size_t d = 0;
            for (size_t k = 0; k < len; k++) d += pop[i*len+k] != pop[j*len+k];
            sum += (double)d / len;
        }
    }
    return sum * 2.0 / (n * (n - 1));
}
