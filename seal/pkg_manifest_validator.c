/* SEAL package manifest validator stub */
int seal_validate_pkg_manifest(const char *m) {
    (void)m;
    return 0;
}
int seal_validate_pkg_manifest(const char *m) {
    if (!m) return 0;
    if (m[0] != '{') return 0;
    return 1;
}
#include <stddef.h>

/* SEAL package manifest validator (stdlib extensions) */
int seal_validate_manifest(const char *m, size_t len)
{
	if (!m || len < 8)
		return 0;
	if (m[0] != '{' || m[len-1] != '}')
		return 0;
	return 1;
}
#include <stddef.h>

/* SEAL package manifest validator (hosted stdlib, freestanding C11) */
int seal_validate_manifest(const char *m, size_t len) {
    if (!m || len < 8) return 0;
    if (m[0] != '{' || m[len-1] != '}') return 0;
    /* minimal hosted stdlib check: require "name" and "version" keys */
    const char *p = m;
    int has_name = 0, has_ver = 0;
    while ((p = (const char *)__builtin_memchr(p, '"', len - (p - m)))) {
        if (__builtin_strncmp(p, "\"name\"", 6) == 0) has_name = 1;
        if (__builtin_strncmp(p, "\"version\"", 9) == 0) has_ver = 1;
        p++;
    }
    return has_name && has_ver;
}
