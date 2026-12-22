#include <stdint.h>
double mfe_reporter(double entry, double high) {
    if (high <= entry) return 0.0;
    return high - entry;
}
