#include <stdint.h>

double paper_gap_fill_prob(double gap, double vol) {
    if (gap <= 0.0) return 1.0;
    if (vol <= 0.0) vol = 0.01;
    double p = 1.0 / (1.0 + gap * vol);
    return p > 1.0 ? 1.0 : (p < 0.0 ? 0.0 : p);
}
