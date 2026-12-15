#include "evolve.h"

int volume_profile_node_filter(double* nodes, size_t n, double vol) {
    if (!nodes || n == 0 || vol <= 0.0) return 0;
    double sum = 0.0;
    for (size_t i = 0; i < n; i++) sum += nodes[i];
    return (sum / n) > vol ? 1 : 0;
}
