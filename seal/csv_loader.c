#include <stddef.h>

size_t seal_parse_csv_header(const char *line, const char **fields, size_t max_fields) {
    size_t n = 0;
    const char *p = line;
    while (*p && n < max_fields) {
        fields[n++] = p;
        while (*p && *p != ',') p++;
        if (*p == ',') *p++ = '\0';
    }
    return n;
}
