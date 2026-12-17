#include <stdint.h>

typedef struct {
    int32_t bins[21];
    uint32_t count;
} rdist;

static rdist rd;

void rdist_add(double r) {
    int32_t b = (int32_t)((r + 5.0) * 2.0);
    if (b < 0) b = 0;
    if (b > 20) b = 20;
    rd.bins[b]++;
    rd.count++;
}

uint32_t rdist_get(int32_t bin) {
    return (bin >= 0 && bin <= 20) ? rd.bins[bin] : 0;
}
