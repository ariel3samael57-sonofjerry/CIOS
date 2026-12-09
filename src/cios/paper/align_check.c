#include <stdbool.h>

bool multi_timeframe_alignment_check(int tf1, int tf2, int tf3) {
    if (tf1 == tf2 && tf2 == tf3) return true;
    if ((tf1 > tf2 && tf2 > tf3) || (tf1 < tf2 && tf2 < tf3)) return true;
    return false;
}
