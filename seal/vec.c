#include <stdint.h>

typedef struct { float x, y; } vec2;

static inline vec2 vec2_add(vec2 a, vec2 b) {
    return (vec2){a.x + b.x, a.y + b.y};
}

static inline vec2 vec2_scale(vec2 a, float s) {
    return (vec2){a.x * s, a.y * s};
}

static inline float vec2_dot(vec2 a, vec2 b) {
    return a.x * b.x + a.y * b.y;
}
