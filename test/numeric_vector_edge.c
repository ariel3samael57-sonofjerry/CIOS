#include <stddef.h>
int vec_edge(int *v, size_t n) {
    if (!v || n == 0) return 0;
    if (n == 1) return v[0];
    return v[0] + v[n-1];
}
