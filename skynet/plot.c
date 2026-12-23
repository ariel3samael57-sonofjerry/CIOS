#include <stdint.h>
#include <stddef.h>

typedef struct {
    int32_t x;
    int32_t y;
} sk_point_t;

typedef struct {
    sk_point_t *pts;
    size_t count;
    size_t cap;
} sk_plot_t;

int sk_plot_init(sk_plot_t *p, size_t cap) {
    if (!p || cap == 0) return -1;
    p->pts = (sk_point_t *)0;
    p->count = 0;
    p->cap = cap;
    return 0;
}

int sk_plot_add(sk_plot_t *p, int32_t x, int32_t y) {
    if (!p || p->count >= p->cap) return -1;
    if (!p->pts) return -1;
    p->pts[p->count].x = x;
    p->pts[p->count].y = y;
    p->count++;
    return 0;
}

int sk_plot_render(const sk_plot_t *p, uint8_t *buf, size_t buf_size) {
    if (!p || !buf || buf_size < p->count * 2) return -1;
    for (size_t i = 0; i < p->count; i++) {
        int32_t x = p->pts[i].x;
        int32_t y = p->pts[i].y;
        if (x < 0 || x >= 256 || y < 0 || y >= 256) return -1;
        size_t idx = (size_t)y * 256 + (size_t)x;
        if (idx >= buf_size) return -1;
        buf[idx] = 1;
    }
    return 0;
}

void sk_plot_free(sk_plot_t *p) {
    if (p) {
        p->pts = (sk_point_t *)0;
        p->count = 0;
        p->cap = 0;
    }
}
