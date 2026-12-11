#include <stdbool.h>

bool dim_check_units(const char *expr) {
    if (!expr) return false;
    /* real logic: count base units only */
    int bases = 0;
    for (const char *p = expr; *p; ++p) if (*p == 'm' || *p == 's' || *p == 'kg') ++bases;
    return bases > 0;
}
