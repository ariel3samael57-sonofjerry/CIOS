#include <stdbool.h>

int pareto_update(uint32_t *front, uint32_t *cand, int objs, int cap) {
    for (int i = 0; i < cap; i++) {
        int dom = 0, worse = 0;
        for (int j = 0; j < objs; j++) {
            if (front[i*objs+j] > cand[j]) worse = 1;
            if (front[i*objs+j] < cand[j]) dom = 1;
        }
        if (dom && !worse) return 0;
    }
    /* insert logic elided for minimal patch */
    return 1;
}

bool pareto_dominates(const int *a, const int *b, int n) {
    bool better = false;
    for (int i = 0; i < n; i++) {
        if (a[i] > b[i]) return false;
        if (a[i] < b[i]) better = true;
    }
    return better;
}

void pareto_sort(int *pop, int m, int n) {
    for (int i = 0; i < m; i++) {
        for (int j = i + 1; j < m; j++) {
            if (pareto_dominates(&pop[j * n], &pop[i * n], n))
                for (int k = 0; k < n; k++) {
                    int t = pop[i * n + k]; pop[i * n + k] = pop[j * n + k]; pop[j * n + k] = t;
                }
        }
    }
}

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
