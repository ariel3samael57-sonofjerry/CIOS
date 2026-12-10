#include <stdint.h>

static double paper_sar(double high, double low, double sar, double af, int longpos) {
    if (longpos) {
        if (high > sar) sar += af * (high - sar);
        if (low < sar) { sar = low; af = 0.02; }
    } else {
        if (low < sar) sar += af * (sar - low);
        if (high > sar) { sar = high; af = 0.02; }
    }
    return sar;
}
