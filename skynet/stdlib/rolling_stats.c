#include <stddef.h>

static double win[16];
static size_t head, count;

double skynet_rolling_mean(double x) {
    if (count < 16) count++;
    win[head] = x;
    head = (head + 1) & 15;
    double s = 0;
    for (size_t i = 0; i < count; i++) s += win[i];
    return s / count;
}
