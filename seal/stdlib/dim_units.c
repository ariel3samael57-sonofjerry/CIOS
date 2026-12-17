#include <stdint.h>
typedef struct { double v; uint32_t dim; } unit_t;
static inline int units_ok(unit_t a, unit_t b) { return a.dim == b.dim; }
void ode_step(unit_t *y, unit_t k, double dt) {
  if (units_ok(*y, k)) y->v += k.v * dt;
}
