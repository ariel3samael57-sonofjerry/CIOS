#include <assert.h>
#include <math.h>

typedef struct { double x, y; } vec2;

static vec2 vec2_add(vec2 a, vec2 b) { return (vec2){a.x+b.x, a.y+b.y}; }
static vec2 vec2_sub(vec2 a, vec2 b) { return (vec2){a.x-b.x, a.y-b.y}; }
static double vec2_dot(vec2 a, vec2 b) { return a.x*b.x + a.y*b.y; }
static double vec2_norm(vec2 a) { return sqrt(vec2_dot(a,a)); }

static void test_vec2(void) {
    vec2 a = {1,2}, b={3,4};
    vec2 c = vec2_add(a,b);
    assert(c.x==4 && c.y==6);
    vec2 d = vec2_sub(b,a);
    assert(d.x==2 && d.y==2);
    assert(vec2_dot(a,b)==11);
    assert(fabs(vec2_norm(a)-sqrt(5))<1e-9);
}

int main(void) { test_vec2(); return 0; }
