#include <stddef.h>

int kraken_backtest_export_csv(const char *rows[], size_t n, char *out, size_t cap) {
    size_t pos = 0;
    for (size_t i = 0; i < n; ++i) {
        const char *r = rows[i];
        while (*r && pos + 1 < cap) out[pos++] = *r++;
        if (pos + 1 < cap) out[pos++] = '\n';
        else return -1;
    }
    if (pos < cap) out[pos] = '\0';
    return (int)pos;
}
