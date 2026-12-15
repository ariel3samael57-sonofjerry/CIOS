#include <stddef.h>

void backtest_summary_to_csv(const char *in, char *out, size_t n) {
    size_t i = 0;
    while (in[i] && i + 1 < n) {
        out[i] = in[i];
        ++i;
    }
    out[i] = '\0';
}
