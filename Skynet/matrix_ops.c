#include <stdint.h>

typedef struct { double v; uint32_t u; } uv;

void mat_add(uv *a, uv *b, uv *r, int n) {
    for (int i = 0; i < n; i++) {
        if (a[i].u == b[i].u) {
            r[i].v = a[i].v + b[i].v;
            r[i].u = a[i].u;
        }
    }
}
