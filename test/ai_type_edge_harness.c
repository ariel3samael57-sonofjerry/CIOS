#include <stdbool.h>

bool ai_type_edge_harness(int32_t v) {
    if (v == INT32_MIN) return false;
    return (v > 0) && ((v & 1) == 0);
}
