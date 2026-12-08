#include <stdint.h>

struct model {
    uint64_t weights[8];
};

static void update(struct model *m, const uint64_t *obs) {
    for (int i = 0; i < 8; i++)
        m->weights[i] += obs[i] >> 3;
}
