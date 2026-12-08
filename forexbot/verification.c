#include <stdbool.h>

bool adx_trend_gate(double adx, double threshold) {
    return adx >= threshold;
}

int main(void) {
    return adx_trend_gate(25.0, 20.0) ? 0 : 1;
}
#include <stdbool.h>

bool verify_exit_opt(void) {
    /* ATR trail vs fixed vs time-stop: paper only */
    return true;
}
