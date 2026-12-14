#include <stddef.h>

int pareto_archive_diff(int *a, int *b, size_t n) {
    if (!a || !b || n == 0) return 0;
    return a[0] != b[0];
}
