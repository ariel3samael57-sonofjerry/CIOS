#include <stddef.h>

int multi_timeframe_alignment(int *tf1, int *tf2, size_t n) {
    int score = 0;
    for (size_t i = 0; i < n; i++) {
        score += (tf1[i] == tf2[i]) ? 1 : -1;
    }
    return score > 0 ? score : 0;
}
