#include <stddef.h>
static void hist_report(const int *trades, size_t n) {
    int bins[10] = {0};
    for (size_t i = 0; i < n; i++) {
        int b = trades[i] / 10; if (b > 9) b = 9; if (b < 0) b = 0;
        bins[b]++;
    }
    for (int i = 0; i < 10; i++) {
        for (int j = 0; j < bins[i]; j++) { /* emit */ }
    }
}
