#include <stdbool.h>

/* paper-only indicator: Paper or testnet only. No mainnet. */
bool bollinger_squeeze_detector(double upper, double lower, double middle) {
    double bandwidth = upper - lower;
    if (bandwidth < 0.01 * middle) {
        return true;
    }
    return false;
}
