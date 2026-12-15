#include <assert.h>
#include <math.h>
#include "seal/vec.h"

int main(void) {
    vec3 a = {3.0f, 4.0f, 0.0f};
    vec3 b = {0.0f, 0.0f, 1.0f};
    float n = seal_vec_norm(a);
    assert(fabsf(n - 5.0f) < 1e-6f);
    vec3 c = seal_vec_cross(a, b);
    assert(fabsf(c.x - 4.0f) < 1e-6f);
    assert(fabsf(c.y + 3.0f) < 1e-6f);
    assert(fabsf(c.z) < 1e-6f);
    return 0;
}
#include "seal.h"
#include <assert.h>
int main(void) {
    vec3 a = {1,0,0}, b = {0,1,0}, c;
    seal_cross(&c, &a, &b);
    assert(c.x == 0 && c.y == 0 && c.z == 1);
    assert(seal_norm(&c) == 1);
    return 0;
}
