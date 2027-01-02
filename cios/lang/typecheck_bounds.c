#include <stdint.h>
#include <stdbool.h>

typedef struct {
    int32_t min;
    int32_t max;
} Bounds;

typedef struct {
    Bounds bounds;
    bool valid;
} BoundsCheckResult;

BoundsCheckResult check_array_bounds(int32_t index, int32_t array_size) {
    BoundsCheckResult result;
    result.valid = false;
    result.bounds.min = 0;
    result.bounds.max = array_size > 0 ? array_size - 1 : -1;

    if (array_size <= 0) {
        return result;
    }

    if (index >= 0 && index < array_size) {
        result.valid = true;
    }

    return result;
}

int main(void) {
    BoundsCheckResult r1 = check_array_bounds(0, 5);
    if (!r1.valid) return 1;

    BoundsCheckResult r2 = check_array_bounds(4, 5);
    if (!r2.valid) return 2;

    BoundsCheckResult r3 = check_array_bounds(5, 5);
    if (r3.valid) return 3;

    BoundsCheckResult r4 = check_array_bounds(-1, 5);
    if (r4.valid) return 4;

    BoundsCheckResult r5 = check_array_bounds(0, 0);
    if (r5.valid) return 5;

    return 0;
}
