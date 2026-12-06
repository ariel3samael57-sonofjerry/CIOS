#include <stdbool.h>

bool dim_check(int d1, int d2) {
    return d1 == d2;
}

bool dim_add(int d1, int d2, int *out) {
    if (d1 != d2) return false;
    *out = d1;
    return true;
}
