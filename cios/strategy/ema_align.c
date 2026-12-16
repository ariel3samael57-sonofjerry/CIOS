#include <stdbool.h>

bool multi_tf_ema_aligned(long tf1, long tf2, long tf3) {
    if (tf1 <= 0 || tf2 <= 0 || tf3 <= 0) return false;
    return (tf1 > tf2) && (tf2 > tf3);
}
