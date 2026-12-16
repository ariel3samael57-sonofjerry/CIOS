#include <stdbool.h>
bool adx_slope_ok(double slope, double thresh) {
    return slope >= thresh;
}
