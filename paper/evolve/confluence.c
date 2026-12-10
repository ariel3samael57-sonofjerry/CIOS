#include <stdint.h>

int32_t multi_timeframe_confluence_score(int32_t* scores, size_t n) {
    if (!scores || n == 0) return 0;
    int32_t sum = 0;
    for (size_t i = 0; i < n; i++) sum += scores[i];
    return sum / (int32_t)n;
}
