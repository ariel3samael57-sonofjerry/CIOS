#include <stdbool.h>

bool paper_entry_filter(double adx, double slope) {
    const double thresh = 25.0;
    return adx > thresh && slope > 0.0;
}
