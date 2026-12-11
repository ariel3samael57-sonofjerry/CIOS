#include <stdbool.h>
#include <stddef.h>

struct objective {
    int cost;
    int quality;
};

bool dominates(struct objective a, struct objective b) {
    return (a.cost <= b.cost && a.quality >= b.quality) &&
           (a.cost < b.cost || a.quality > b.quality);
}

size_t pareto_front(struct objective *points, size_t n, bool *front) {
    size_t count = 0;
    for (size_t i = 0; i < n; i++) {
        front[i] = true;
        for (size_t j = 0; j < n; j++) {
            if (i != j && dominates(points[j], points[i])) {
                front[i] = false;
                break;
            }
        }
        if (front[i]) count++;
    }
    return count;
}
