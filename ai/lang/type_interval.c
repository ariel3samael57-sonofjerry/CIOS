#include "type.h"

typedef struct { double lo, hi; } interval_t;

int type_check_interval(const interval_t *i) {
    if (!i) return 0;
    return i->lo <= i->hi;
}
