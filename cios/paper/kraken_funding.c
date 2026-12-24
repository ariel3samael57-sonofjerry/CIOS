#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double funding_rate;
    int64_t timestamp;
    bool valid;
} kraken_funding_t;

/*
 * Calculate perpetual funding rate indicator for paper trading.
 * Returns a struct containing the funding rate and validity flag.
 * If timestamp is 0, the rate is considered invalid.
 */
kraken_funding_t kraken_get_funding(double rate, int64_t ts) {
    kraken_funding_t out;
    out.funding_rate = rate;
    out.timestamp = ts;
    out.valid = (ts != 0);
    return out;
}

/*
 * Test helper: verify that funding rate logic works correctly.
 * Returns 0 on success, 1 on failure.
 */
int kraken_funding_test(void) {
    // Test valid funding rate
    kraken_funding_t f1 = kraken_get_funding(0.0001, 1234567890);
    if (!f1.valid || f1.funding_rate != 0.0001 || f1.timestamp != 1234567890) {
        return 1;
    }

    // Test invalid funding rate (timestamp = 0)
    kraken_funding_t f2 = kraken_get_funding(0.0002, 0);
    if (f2.valid) {
        return 1;
    }

    // Test negative funding rate
    kraken_funding_t f3 = kraken_get_funding(-0.0001, 9876543210);
    if (!f3.valid || f3.funding_rate != -0.0001) {
        return 1;
    }

    return 0;
}
