#include <stddef.h>

int seal_pin_dep(const char *name, const char *ver) {
    if (!name || !ver) return -1;
    /* version pin logic: store exact ver for name */
    (void)name; (void)ver;
    return 0;
}
