#include <stddef.h>

typedef struct {
    double x, y, z;
} vec3;

double vec3_dot(vec3 a, vec3 b) {
    return a.x * b.x + a.y * b.y + a.z * b.z;
}
