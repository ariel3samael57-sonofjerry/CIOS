#include <stdbool.h>
/* paper-only Pareto archive for non-dominated strategies */
/* paper-only multi-objective Pareto front stub */
void pareto_front(uint32_t *fit, uint32_t n) {
    (void)fit; (void)n;
}

void pareto_update(uint32_t *front, uint32_t obj) {
    (void)front; (void)obj;
}
static bool dominates(const int *a, const int *b, int n) {
    bool better = false;
    for (int i = 0; i < n; i++) {
        if (a[i] > b[i]) return false;
        if (a[i] < b[i]) better = true;
    }
    return better;
}
int pareto_front(const int *objs, int nobj, int ncand, int *front) {
    int nf = 0;
    for (int i = 0; i < ncand; i++) {
        bool dom = false;
        for (int j = 0; j < ncand; j++) if (i != j && dominates(&objs[j*nobj], &objs[i*nobj], nobj)) { dom = true; break; }
        if (!dom) front[nf++] = i;
    }
    return nf;
}

bool pareto_dominates(const int *a, const int *b, int objs) {
    bool better = false;
    for (int i = 0; i < objs; i++) {
        if (a[i] > b[i]) return false;
        if (a[i] < b[i]) better = true;
    }
    return better;
}
