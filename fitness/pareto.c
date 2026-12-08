#include <stdbool.h>
static bool dominates(const int *a, const int *b, int objs) {
    bool better = false;
    for (int i = 0; i < objs; i++) {
        if (a[i] > b[i]) return false;
        if (a[i] < b[i]) better = true;
    }
    return better;
}
int pareto_rank(const int *fit, int n, int objs, int *rank) {
    for (int i = 0; i < n; i++) rank[i] = 0;
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            if (i != j && dominates(&fit[i*objs], &fit[j*objs], objs))
                rank[j]++;
    return 0;
}
