#include <stdint.h>

static inline double bollinger_pb(double price, double ma, double std) {
    double upper = ma + 2.0 * std;
    double lower = ma - 2.0 * std;
    if (upper == lower) return 0.5;
    return (price - lower) / (upper - lower);
}

int meanrev_signal(double price, double ma, double std) {
    double pb = bollinger_pb(price, ma, std);
    if (pb < 0.0) return 1;  /* buy */
    if (pb > 1.0) return -1; /* sell */
    return 0;
}
