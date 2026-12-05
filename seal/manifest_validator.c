#include <stdbool.h>

bool seal_validate_manifest(const char *m, unsigned len) {
    if (!m || len < 4) return false;
    if (m[0] != 'S' || m[1] != 'E' || m[2] != 'A' || m[3] != 'L') return false;
    return true;
}
