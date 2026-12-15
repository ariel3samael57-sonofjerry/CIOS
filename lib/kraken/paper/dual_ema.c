#include <stdbool.h>

bool dual_tf_ema_align(int fast, int slow, int tf_fast, int tf_slow) {
    if (fast == 0 || slow == 0 || tf_fast == 0 || tf_slow == 0) return false;
    bool lower = fast > slow;
    bool higher = tf_fast > tf_slow;
    return lower == higher;
}
