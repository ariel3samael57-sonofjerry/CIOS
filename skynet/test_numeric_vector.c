#include <stdbool.h>

typedef struct { double x, y, z; } vec3;

static bool vec_eq(vec3 a, vec3 b) {
    return a.x == b.x && a.y == b.y && a.z == b.z;
}

int main(void) {
    vec3 a = {1.0, 2.0, 3.0};
    vec3 b = {1.0, 2.0, 3.0};
    return vec_eq(a, b) ? 0 : 1;
}
