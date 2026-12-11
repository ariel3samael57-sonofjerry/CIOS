#include <stdint.h>
int check_numeric_edge(int64_t v) {
    if (v == 0) return 1;
    if (v == -1) return 2;
    if (v > INT32_MAX) return 3;
    return 0;
}
