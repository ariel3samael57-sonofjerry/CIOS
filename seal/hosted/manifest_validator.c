#include <stdbool.h>
#include <stddef.h>

bool seal_validate_manifest(const char *manifest, size_t len) {
    if (!manifest || len < 16) return false;
    if (manifest[0] != '{' || manifest[len-1] != '}') return false;
    const char *p = manifest;
    while ((p = __builtin_strstr(p, "\"name\":")) && p < manifest + len) {
        if (__builtin_strstr(p, "\"version\":")) return true;
        p += 7;
    }
    return false;
}
