#include <stdint.h>

typedef struct {
    int32_t buckets[21];
    uint32_t count;
} r_mult_tracker;

static r_mult_tracker t;

void r_mult_record(int32_t r_x10) {
    if (r_x10 < -100) r_x10 = -100;
    if (r_x10 > 100) r_x10 = 100;
    int idx = (r_x10 + 100) / 10;
    if (idx < 0) idx = 0;
    if (idx > 20) idx = 20;
    t.buckets[idx]++;
    t.count++;
}
