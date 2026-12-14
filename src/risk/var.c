#include <stdint.h>

static double returns[256];
static size_t head;

double rolling_var(double r, size_t win) {
    returns[head] = r;
    head = (head + 1) & 255;
    if (win > 256) win = 256;
    double sum = 0, sq = 0;
    for (size_t i = 0; i < win; i++) {
        double v = returns[(head - win + i) & 255];
        sum += v;
        sq += v * v;
    }
    double mean = sum / win;
    double var = sq / win - mean * mean;
    return var < 0 ? 0 : var;
}
