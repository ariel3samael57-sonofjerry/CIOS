#include <stdint.h>
#include <stdbool.h>

typedef struct {
    uint64_t price;
    uint64_t ts;
} VsrTick;

typedef struct {
    VsrTick ticks[64];
    uint8_t count;
    uint8_t window;
    uint64_t base_size;
    uint64_t max_size;
    uint64_t min_size;
    uint64_t vol_floor;
    uint64_t vol_cap;
} VsrState;

static uint64_t vsr_abs_diff(uint64_t a, uint64_t b) {
    return a > b ? a - b : b - a;
}

uint64_t vsr_compute_size(VsrState *s, uint64_t current_price) {
    if (!s || s->count < 2) return s ? s->base_size : 0;

    uint64_t sum = 0;
    uint8_t n = s->count;
    for (uint8_t i = 1; i < n; i++) {
        sum += vsr_abs_diff(s->ticks[i].price, s->ticks[i-1].price);
    }
    uint64_t avg_vol = sum / (n - 1);

    if (avg_vol < s->vol_floor) avg_vol = s->vol_floor;
    if (avg_vol > s->vol_cap) avg_vol = s->vol_cap;

    uint64_t denom = avg_vol + 1;
    uint64_t size = (s->base_size * s->vol_cap) / denom;

    if (size > s->max_size) size = s->max_size;
    if (size < s->min_size) size = s->min_size;

    return size;
}

void vsr_push(VsrState *s, uint64_t price, uint64_t ts) {
    if (!s) return;
    if (s->count >= s->window) {
        for (uint8_t i = 0; i < s->count - 1; i++) s->ticks[i] = s->ticks[i+1];
        s->count--;
    }
    s->ticks[s->count].price = price;
    s->ticks[s->count].ts = ts;
    s->count++;
}
