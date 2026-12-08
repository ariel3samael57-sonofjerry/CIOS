#include <stdint.h>

typedef struct { int64_t win; int64_t loss; } sig_t;

int64_t expectancy(sig_t *s, size_t n) {
    int64_t sum = 0;
    for (size_t i = 0; i < n; i++)
        sum += s[i].win - s[i].loss;
    return n ? sum / (int64_t)n : 0;
}
