#include <stddef.h>

int cios_csv_parse(const char *buf, size_t len, int *out, size_t max_rows, size_t max_cols) {
    size_t r = 0, c = 0, i = 0;
    int val = 0, neg = 0;
    for (i = 0; i < len && r < max_rows; ++i) {
        char ch = buf[i];
        if (ch == ',') { out[r*max_cols + c] = neg ? -val : val; val = 0; neg = 0; ++c; if (c >= max_cols) return -1; }
        else if (ch == '\n') { out[r*max_cols + c] = neg ? -val : val; val = 0; neg = 0; c = 0; ++r; if (r >= max_rows) break; }
        else if (ch == '-') neg = 1;
        else if (ch >= '0' && ch <= '9') val = val * 10 + (ch - '0');
    }
    if (c > 0 && r < max_rows) { out[r*max_cols + c] = neg ? -val : val; ++r; }
    return (int)r;
}
