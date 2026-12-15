#include <stdbool.h>

bool fp_error_bound(double a, double b, double eps) {
    double d = a - b;
    if (d < 0) d = -d;
    double m = a;
    if (b > m) m = b;
    if (m < 0) m = -m;
    return d <= eps * m;
}
