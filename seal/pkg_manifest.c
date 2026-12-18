#include <stddef.h>

int seal_parse_manifest(const char *m, size_t len) {
    if (!m || len < 8) return 0;
    if (m[0] != 'p' || m[1] != 'k' || m[2] != 'g') return 0;
    for (size_t i = 0; i < len - 3; i++) {
        if (m[i] == '\n' && m[i+1] == 'v' && m[i+2] == 'e' && m[i+3] == 'r') return 1;
    }
    return 0;
}

int seal_parse_manifest(const char *buf, size_t len) {
    if (!buf || !len) return -1;
    /* minimal stdlib manifest: require "name:" and "ver:" */
    const char *p = buf;
    int has_name = 0, has_ver = 0;
    while (len--) {
        if (*p == 'n' && len > 5 && !has_name) has_name = 1;
        if (*p == 'v' && len > 4 && !has_ver) has_ver = 1;
        p++;
    }
    return (has_name && has_ver) ? 0 : -2;
}
