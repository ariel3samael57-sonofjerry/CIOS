#include <stddef.h>

double aroon_osc(const double *hi, const double *lo, size_t n, size_t p) {
    if (!hi || !lo || n < p || p == 0) return 0.0;
    size_t up = 0, dn = 0;
    double maxh = hi[n-p], minh = lo[n-p];
    for (size_t i = n-p+1; i < n; ++i) {
        if (hi[i] > maxh) { maxh = hi[i]; up = n-1-i; }
        if (lo[i] < minh) { minh = lo[i]; dn = n-1-i; }
    }
    double aup = ((p - up) * 100.0) / p;
    double adn = ((p - dn) * 100.0) / p;
    return aup - adn;
}
