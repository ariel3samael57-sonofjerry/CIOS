#include <stddef.h>

double diversity_metric(const void *pop, size_t individuals, size_t size) {
    const unsigned char *p = pop;
    double sum = 0.0;
    for (size_t i = 0; i < individuals; i++) {
        for (size_t j = i + 1; j < individuals; j++) {
            size_t diff = 0;
            for (size_t k = 0; k < size; k++) {
                if (p[i * size + k] != p[j * size + k]) diff++;
            }
            sum += (double)diff;
        }
    }
    size_t pairs = individuals * (individuals - 1) / 2;
    return pairs ? sum / (pairs * size) : 0.0;
}
