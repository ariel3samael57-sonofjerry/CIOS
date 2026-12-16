#include <stddef.h>

int multi_tf_signal(int* tfs, size_t n, int model_fallback) {
    if (!tfs || n < 2) return 0;
    int agg = 0;
    for (size_t i = 0; i < n; i++) agg += tfs[i];
    if (model_fallback) agg /= (int)n;
    return agg > 0 ? 1 : (agg < 0 ? -1 : 0);
}
