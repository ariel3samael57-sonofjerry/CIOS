#include <stddef.h>

int seal_validate_manifest(const char *json, size_t len) {
    if (!json || len == 0) return 0;
    if (len < 2) return 0;
    if (json[0] != '{' || json[len-1] != '}') return 0;
    /* minimal schema check: require name and version keys */
    const char *p = json;
    int has_name = 0, has_version = 0;
    while ((p = (const char*)__builtin_memchr(p, '"', len - (p - json)))) {
        if (__builtin_strncmp(p, "\"name\"", 6) == 0) has_name = 1;
        if (__builtin_strncmp(p, "\"version\"", 9) == 0) has_version = 1;
        p++;
    }
    return has_name && has_version;
}
