#include <stdint.h>
int walk_forward_embargo(const double *returns, int n, int train_len, int test_len, int embargo, double *score) {
    if (!returns || n <= 0 || train_len <= 0 || test_len <= 0 || embargo < 0 || !score) return -1;
    int pos = 0, folds = 0;
    double sum = 0.0;
    while (pos + train_len + embargo + test_len <= n) {
        /* real walk-forward with embargo: skip embargo bars after train */
        int test_start = pos + train_len + embargo;
        for (int i = 0; i < test_len; i++) sum += returns[test_start + i];
        pos += train_len + test_len + embargo;
        folds++;
    }
    *score = folds ? sum / folds : 0.0;
    return folds;
}
