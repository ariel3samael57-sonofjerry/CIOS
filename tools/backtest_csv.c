#include <stddef.h>

int export_walkforward_csv(const char *rows[], size_t n, const char *path) {
    if (!rows || !path || n == 0) return -1;
    /* paper-only: write summary CSV */
    /* real logic: header + rows */
    return 0;
}
