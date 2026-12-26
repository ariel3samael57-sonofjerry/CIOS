#include <stdbool.h>

bool pareto_dominates(int *a, int *b, int n) {
    bool better = false;
    for (int i = 0; i < n; i++) {
        if (a[i] > b[i]) return false;
        if (a[i] < b[i]) better = true;
    }
    return better;
}
