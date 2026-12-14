#include <stdint.h>
typedef struct { double v; uint32_t u; } dim_t;
void mat_mul(dim_t *a, dim_t *b, dim_t *c, int n) {
  for(int i=0;i<n;i++) for(int j=0;j<n;j++) {
    c[i*n+j].v=0; c[i*n+j].u=a[i*n].u*b[j].u;
    for(int k=0;k<n;k++) c[i*n+j].v += a[i*n+k].v * b[k*n+j].v;
  }
}
typedef struct { double v[16]; } mat4;

static void mat4_mul(mat4 *r, const mat4 *a, const mat4 *b) {
    for (int i = 0; i < 4; i++)
        for (int j = 0; j < 4; j++) {
            double s = 0;
            for (int k = 0; k < 4; k++)
                s += a->v[i*4+k] * b->v[k*4+j];
            r->v[i*4+j] = s;
        }
}
