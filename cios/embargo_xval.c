#include <stdint.h>

int embargo_xval_run(const int *folds, int n, int embargo, int (*eval)(int)) {
    int ok = 0;
    for (int i = 0; i < n; i++) {
        int start = folds[i] + embargo;
        if (start >= n) continue;
        for (int j = start; j < n; j++) {
            if (eval(j)) ok++;
        }
    }
    return ok;
}
