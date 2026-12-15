#include <stdbool.h>

typedef struct {
    double objs[4];
} fit_t;

bool pareto_dom(const fit_t *a, const fit_t *b, int n) {
    bool le = true, lt = false;
    for (int i = 0; i < n; i++) {
        if (a->objs[i] > b->objs[i]) le = false;
        if (a->objs[i] < b->objs[i]) lt = true;
    }
    return le && lt;
}
