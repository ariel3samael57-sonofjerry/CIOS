#include <stdint.h>

static int32_t weights[3] = {50, 30, 20};

int32_t krakenbot_sensitivity(int32_t obj, int32_t delta) {
    if (obj < 0 || obj > 2) return -1;
    int32_t base = weights[obj];
    weights[obj] += delta;
    if (weights[obj] < 0) weights[obj] = 0;
    if (weights[obj] > 100) weights[obj] = 100;
    int32_t score = (weights[0] * 2 + weights[1] * 3 + weights[2]) / 3;
    weights[obj] = base;
    return score;
}
