#include <stddef.h>
typedef struct { size_t n; double *d; } vec;
static int inrange(const vec *v, size_t i) { return v && i < v->n; }
double vec_get(const vec *v, size_t i) { return inrange(v,i) ? v->d[i] : 0.0; }
void vec_set(vec *v, size_t i, double x) { if (inrange(v,i)) v->d[i]=x; }
double dot(const vec *a, const vec *b) {
  if (!a || !b || a->n != b->n) return 0.0;
  double s=0.0; for (size_t i=0;i<a->n;i++) s+=a->d[i]*b->d[i]; return s;
}
