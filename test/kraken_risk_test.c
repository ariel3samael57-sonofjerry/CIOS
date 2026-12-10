#include <stddef.h>

static int kraken_position_size(double equity, double risk_pct, double stop_dist) {
    if (stop_dist <= 0.0) return 0;
    return (int)((equity * risk_pct) / stop_dist);
}

int main(void) {
    if (kraken_position_size(10000.0, 0.01, 50.0) != 2) return 1;
    if (kraken_position_size(5000.0, 0.01, 25.0) != 2) return 1;
    if (kraken_position_size(10000.0, 0.01, 0.0) != 0) return 1;
    return 0;
}
