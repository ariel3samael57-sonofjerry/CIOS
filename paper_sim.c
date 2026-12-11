#include <stdbool.h>

static double sar = 0.0;
static double af = 0.02;

double paper_trailing_sar(double high, double low, bool is_long) {
    if (sar == 0.0) sar = low;
    if (is_long) {
        if (high > sar) sar += af * (high - sar);
        if (af < 0.2) af += 0.02;
    } else {
        if (low < sar) sar -= af * (sar - low);
        if (af < 0.2) af += 0.02;
    }
    return sar;
}
