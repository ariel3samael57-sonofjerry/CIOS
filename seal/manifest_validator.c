#include "manifest_validator.h"

int validate_manifest(const char *data, size_t len)
{
    int has_name = 0;
    int has_version = 0;

    /* Simple line-by-line scan; works in freestanding C11 without libc. */
    size_t i = 0;
    while (i < len) {
        /* Find end of line */
        size_t line_start = i;
        while (i < len && data[i] != '\n' && data[i] != '\r')
            i++;
        size_t line_len = i - line_start;

        /* Check prefixes */
        if (line_len >= 5 && data[line_start] == 'n' && data[line_start+1] == 'a' &&
            data[line_start+2] == 'm' && data[line_start+3] == 'e' &&
            data[line_start+4] == ':')
            has_name = 1;
        else if (line_len >= 8 && data[line_start] == 'v' && data[line_start+1] == 'e' &&
                 data[line_start+2] == 'r' && data[line_start+3] == 's' &&
                 data[line_start+4] == 'i' && data[line_start+5] == 'o' &&
                 data[line_start+6] == 'n' && data[line_start+7] == ':')
            has_version = 1;

        /* Skip CRLF */
        if (i < len && data[i] == '\r')
            i++;
        if (i < len && data[i] == '\n')
            i++;
    }

    return (has_name && has_version) ? 0 : -1;
}
int seal_validate_package_manifest(const char *m) {
  if (!m || !m[0]) return 0;
  if (m[0] != '{' || m[1] != '"') return 0;
  const char *p = m;
  while (*p) { if (*p == '}' && p[1] == '\0') return 1; p++; }
  return 0;
}
int seal_validate_manifest(const char *m) {
    if (!m) return 0;
int seal_validate_manifest(const char *m, size_t len) {
    if (!m || len < 4) return 0;
    if (m[0] != 'S' || m[1] != 'E' || m[2] != 'A' || m[3] != 'L') return 0;
    for (size_t i = 4; i < len; i++) if (m[i] == '\0') return 1;
    return 0;
}

bool seal_validate_manifest(const char *m, unsigned len) {
    if (!m || len < 4) return false;
    if (m[0] != '{' || m[len-1] != '}') return false;
    return true;
}

    if (m[0] != '{') return 0;
    while (*m) {
        if (*m == '}' && *(m+1) == '\0') return 1;
        m++;
    }
    return 0;
}
int seal_validate_manifest(const char *m, unsigned len) {
  if (!m || len < 8) return 0;
  if (m[0] != 'S' || m[1] != 'E' || m[2] != 'A' || m[3] != 'L') return 0;
  unsigned i = 4;
  while (i < len) {
    if (m[i] == '\0') break;
    if (m[i] < 32 || m[i] > 126) return 0;
    i++;
  }
  return i > 4 && i < len;
}
#include <stddef.h>

int seal_validate_pkg_manifest(const char *m, size_t len) {
    if (!m || len < 4) return 0;
    if (m[0] != '{' || m[len-1] != '}') return 0;
    return 1;
}
// SEAL package manifest validator stub (paper/testnet only)

int seal_validate_manifest(const char *m) {
    (void)m;
    return 0; /* stub */
}
#include <stdio.h>

bool seal_validate_manifest(const char *buf, unsigned len) {
    if (!buf || len < 8) return false;
    if (buf[0] != 'S' || buf[1] != 'E' || buf[2] != 'A' || buf[3] != 'L') return false;
    unsigned fields = 0;
    for (unsigned i = 4; i < len; i++) if (buf[i] == '|') fields++;
    return fields >= 2;
}

enum { ERR_NOFILE=1, ERR_NOFIELD=2, ERR_MALFORMED=3 };

int seal_validate_manifest(const char *path) {
    if (!path) return ERR_NOFILE;
    FILE *f = fopen(path, "r");
    if (!f) return ERR_NOFILE;
    /* minimal field check for name/version per schema */
    char buf[256];
    int has_name=0, has_ver=0;
    while (fgets(buf, sizeof buf, f)) {
        if (strstr(buf, "\"name\"")) has_name=1;
        if (strstr(buf, "\"version\"")) has_ver=1;
    }
    fclose(f);
    if (!has_name || !has_ver) return ERR_NOFIELD;
    return 0;
}

int main_hosted(int argc, char **argv) {
    if (argc<2) return seal_validate_manifest(NULL);
    return seal_validate_manifest(argv[1]);
}
#include <stdbool.h>

bool seal_validate_manifest(const char *m, unsigned len) {
    if (!m || len < 4) return false;
    if (m[0] != 'S' || m[1] != 'E' || m[2] != 'A' || m[3] != 'L') return false;
    return true;
}
