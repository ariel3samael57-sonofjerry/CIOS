#include <stdbool.h>

static bool vol_band_filter(double price, double mid, double width) {
    double upper = mid + width;
    double lower = mid - width;
    return price >= lower && price <= upper;
}

int main(void) {
    if (!vol_band_filter(100.0, 100.0, 2.0)) return 1;
    if (vol_band_filter(103.0, 100.0, 2.0)) return 1;
    if (!vol_band_filter(98.0, 100.0, 2.0)) return 1;
    return 0;
}
