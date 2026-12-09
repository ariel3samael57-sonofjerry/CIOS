#include <stddef.h>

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
