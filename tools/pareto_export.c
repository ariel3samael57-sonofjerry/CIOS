#include <stddef.h>

struct point { double objs[4]; };

int pareto_export(const struct point *pts, size_t n, int *front) {
    if (!pts || !front || n == 0) return 0;
    int count = 0;
    for (size_t i = 0; i < n; i++) {
        int dominated = 0;
        for (size_t j = 0; j < n; j++) {
            if (i == j) continue;
            if (pts[j].objs[0] <= pts[i].objs[0] &&
                pts[j].objs[1] <= pts[i].objs[1]) { dominated = 1; break; }
        }
        if (!dominated) front[count++] = (int)i;
    }
    return count;
}
