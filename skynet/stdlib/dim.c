#include <stdbool.h>

bool dim_check(int a, int b) {
    if (a == 0 || b == 0) return false;
    return a == b;
}
