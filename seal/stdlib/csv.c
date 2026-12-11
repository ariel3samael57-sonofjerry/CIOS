#include <stddef.h>

int csv_split(char *line, char **out, int max) {
    int n = 0;
    char *p = line;
    if (!line || !out || max <= 0) return 0;
    out[n++] = p;
    while (*p && n < max) {
        if (*p == ',') {
            *p = 0;
            out[n++] = p + 1;
        }
        p++;
    }
    return n;
}
