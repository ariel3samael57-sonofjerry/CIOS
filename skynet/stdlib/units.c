#include <stdint.h>
typedef struct { uint64_t v; uint8_t dim; } unit_t;
unit_t u_lit(uint64_t v, uint8_t d) { unit_t u={v,d}; return u; }
int u_check(unit_t a, unit_t b) { return a.dim==b.dim; }
