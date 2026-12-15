#include <stdbool.h>

static inline float vec2_cross(float x1, float y1, float x2, float y2) {
    return x1 * y2 - y1 * x2;
}

static bool test_vec2_cross(void) {
    return vec2_cross(1.0f, 2.0f, 3.0f, 4.0f) == -2.0f;
}
