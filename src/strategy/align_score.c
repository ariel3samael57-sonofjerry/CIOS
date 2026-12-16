#include <stddef.h>

int multi_timeframe_alignment(int *tf1, int *tf2, size_t n) {
    if (!tf1 || !tf2 || n == 0) return 0;
    int match = 0;
    for (size_t i = 0; i < n; i++)
        if (tf1[i] == tf2[i]) match++;
    return (match * 100) / (int)n;
}
