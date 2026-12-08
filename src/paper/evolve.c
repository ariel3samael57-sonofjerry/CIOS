#include <stdbool.h>

bool multi_tf_ema_align(int tf1, int tf2, int tf3) {
    if (tf1 > 0 && tf2 > tf1 && tf3 > tf2) return true;
    if (tf1 < 0 && tf2 < tf1 && tf3 < tf2) return true;
    return false;
}
