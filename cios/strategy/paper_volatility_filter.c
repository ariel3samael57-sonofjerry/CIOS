#include <stdint.h>
#include <stddef.h>

typedef struct {
    double window;
    double threshold;
    double last_price;
    double sum;
    double sum_sq;
    size_t count;
    int active;
} VolFilter;

void vol_filter_init(VolFilter *f, double window, double threshold) {
    f->window = window;
    f->threshold = threshold;
    f->last_price = 0.0;
    f->sum = 0.0;
    f->sum_sq = 0.0;
    f->count = 0;
    f->active = 0;
}

int vol_filter_update(VolFilter *f, double price) {
    if (f->count == 0) {
        f->last_price = price;
        f->sum = price;
        f->sum_sq = price * price;
        f->count = 1;
        f->active = 1;
        return 1;
    }

    double diff = price - f->last_price;
    f->sum += price;
    f->sum_sq += price * price;
    f->count++;
    f->last_price = price;

    if (f->count > (size_t)f->window) {
        f->count = (size_t)f->window;
    }

    double mean = f->sum / (double)f->count;
    double variance = (f->sum_sq / (double)f->count) - (mean * mean);
    double std_dev = variance > 0.0 ? variance : 0.0;

    f->active = (std_dev < f->threshold) ? 1 : 0;
    return f->active;
}
