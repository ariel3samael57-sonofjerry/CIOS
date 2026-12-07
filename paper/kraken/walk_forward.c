#include <stdint.h>

static int regime_label_multi_tf(uint64_t tf1, uint64_t tf2) {
    return (tf1 > tf2) ? 1 : 0;
}
