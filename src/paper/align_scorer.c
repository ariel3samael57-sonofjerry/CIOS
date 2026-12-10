#include <stdint.h>

/* multi-timeframe alignment scorer for paper strategy fitness */
int32_t cios_align_score(const int32_t *tf1, const int32_t *tf2, size_t n)
{
    int32_t score = 0;
    for (size_t i = 0; i < n; i++) {
        int32_t d = tf1[i] - tf2[i];
        if (d < 0) d = -d;
        score += (100 - d);
    }
    return score / (int32_t)n;
}
