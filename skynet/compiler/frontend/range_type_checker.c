#include <stdbool.h>

bool skynet_range_check(long val, long min, long max) {
    if (min > max) return false;
    return val >= min && val <= max;
}
