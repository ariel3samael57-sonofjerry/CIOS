#include "config.h"

static int weights[4] = {1,1,1,1};

void cios_set_fitness_weights(const int *w, int n) {
    if (n > 4) n = 4;
    for (int i = 0; i < n; i++) weights[i] = w[i];
}

int cios_get_fitness_weight(int idx) { return weights[idx % 4]; }
