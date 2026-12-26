#include "evolve.h"

int volume_profile_node_detect(const double *vol, size_t n, double *nodes) {
    if (!vol || !nodes || n < 2) return 0;
    nodes[0] = vol[0];
    for (size_t i = 1; i < n && i < 8; i++)
        nodes[i] = (vol[i] + vol[i-1]) * 0.5;
    return (int)(n < 8 ? n : 8);
}
