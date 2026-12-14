#include <stdint.h>

struct pareto_point { uint32_t objs[4]; };

void archive_export(const struct pareto_point *arc, uint32_t n, uint32_t *out)
{
    for (uint32_t i = 0; i < n; i++) {
        for (uint32_t j = 0; j < 4; j++) {
            out[i*4 + j] = arc[i].objs[j];
        }
    }
}
