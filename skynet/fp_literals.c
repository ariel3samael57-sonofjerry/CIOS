#include "skynet/units.h"

fixed_t fp_lit(dim_t d, int64_t v) {
    return units_wrap(d, v << 16);
}
